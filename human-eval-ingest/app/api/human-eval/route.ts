/**
 * Durable human-eval ingest (public).
 * Commits CSV via GitHub Contents API under evaluation/human_eval/submissions/ only.
 *
 * Env (Cursor Secrets — never commit values):
 *   OPENREVIEW_INGEST_TOKEN — fine-grained PAT (Contents write on openreview)
 *   HUMAN_EVAL_SUBMIT_SECRET — shared submit secret (must match sheet config)
 * Optional: OPENREVIEW_REPO, OPENREVIEW_BRANCH
 */

import { timingSafeEqual as nodeTimingSafeEqual } from "node:crypto";

export const runtime = "nodejs";

const DEFAULT_REPO = "238Plutonium/openreview";
const DEFAULT_BRANCH = "cursor/llama33-ovh-bakeoff-22b0";
const SUBMISSIONS_PREFIX = "evaluation/human_eval/submissions/";
const MAX_CSV_BYTES = 200_000;
const RATE_WINDOW_MS = 60_000;
const RATE_MAX_PER_WINDOW = 8;
const SUBMIT_SECRET_HEADER = "x-echo-submit-secret";

type Body = {
  rater?: string;
  scored?: string;
  csv?: string;
  website?: string;
};

/** Exact origins only (no wildcard *.github.io). */
const ALLOWED_ORIGINS = new Set([
  "https://238plutonium.github.io",
  "http://127.0.0.1:3210",
  "http://localhost:3210",
  "http://127.0.0.1:5500",
  "http://localhost:5500",
]);

type RateEntry = { count: number; resetAt: number };
const rateByIp = new Map<string, RateEntry>();

function clientIp(request: Request): string {
  const xf = request.headers.get("x-forwarded-for");
  if (xf) return xf.split(",")[0]?.trim() || "unknown";
  return request.headers.get("x-real-ip") || "unknown";
}

function rateLimit(ip: string): boolean {
  const now = Date.now();
  const cur = rateByIp.get(ip);
  if (!cur || now >= cur.resetAt) {
    rateByIp.set(ip, { count: 1, resetAt: now + RATE_WINDOW_MS });
    return true;
  }
  if (cur.count >= RATE_MAX_PER_WINDOW) return false;
  cur.count += 1;
  return true;
}

function isAllowedOrigin(origin: string | null): boolean {
  if (!origin) return false;
  return ALLOWED_ORIGINS.has(origin);
}

function corsHeaders(origin: string | null): HeadersInit {
  const allow = origin && isAllowedOrigin(origin) ? origin : "https://238plutonium.github.io";
  return {
    "Access-Control-Allow-Origin": allow,
    "Access-Control-Allow-Methods": "POST, OPTIONS",
    "Access-Control-Allow-Headers": `Content-Type, Accept, ${SUBMIT_SECRET_HEADER}`,
    "Access-Control-Max-Age": "86400",
    "Cache-Control": "no-store",
    Vary: "Origin",
  };
}

function json(status: number, payload: Record<string, unknown>, origin: string | null) {
  return new Response(JSON.stringify(payload), {
    status,
    headers: {
      "Content-Type": "application/json; charset=utf-8",
      ...corsHeaders(origin),
    },
  });
}

function secretsMatch(a: string, b: string): boolean {
  const ab = Buffer.from(a);
  const bb = Buffer.from(b);
  if (ab.length !== bb.length) return false;
  return nodeTimingSafeEqual(ab, bb);
}

function safeRater(raw: string): string {
  const cleaned = raw.replace(/[^A-Za-z0-9._-]+/g, "_").replace(/^_+|_+$/g, "");
  return cleaned.slice(0, 40) || "anonymous";
}

function looksLikeCsv(csv: string): boolean {
  const first = csv.split(/\r?\n/).find((l) => l.trim()) || "";
  return /item_num/i.test(first) && /rater_id/i.test(first);
}

/** Only allow writes under evaluation/human_eval/submissions/. */
function submissionPath(rater: string): string {
  const ts = new Date().toISOString().replace(/[-:]/g, "").replace(/\.\d+Z$/, "Z");
  const safe = safeRater(rater);
  const rel = `${SUBMISSIONS_PREFIX}${ts}_${safe}.csv`;
  if (!rel.startsWith(SUBMISSIONS_PREFIX) || rel.includes("..") || rel.includes("//")) {
    throw new Error("invalid submission path");
  }
  return rel;
}

async function githubJson(
  token: string,
  method: string,
  apiPath: string,
  body?: unknown,
): Promise<{ ok: boolean; status: number; data: any }> {
  const resp = await fetch(`https://api.github.com${apiPath}`, {
    method,
    headers: {
      Accept: "application/vnd.github+json",
      Authorization: `Bearer ${token}`,
      "X-GitHub-Api-Version": "2022-11-28",
      "Content-Type": "application/json",
      "User-Agent": "echo-human-eval-ingest",
    },
    body: body === undefined ? undefined : JSON.stringify(body),
  });
  const text = await resp.text();
  let data: any = {};
  try {
    data = text ? JSON.parse(text) : {};
  } catch {
    data = { raw: text.slice(0, 500) };
  }
  return { ok: resp.ok, status: resp.status, data };
}

async function commitCsv(opts: {
  token: string;
  repo: string;
  branch: string;
  rater: string;
  scored: string;
  csv: string;
}): Promise<{ path: string }> {
  const rel = submissionPath(opts.rater);
  const content = Buffer.from(
    opts.csv.endsWith("\n") ? opts.csv : opts.csv + "\n",
    "utf8",
  ).toString("base64");

  const put = await githubJson(opts.token, "PUT", `/repos/${opts.repo}/contents/${rel}`, {
    message: `Add human-eval submission from ${safeRater(opts.rater)}`,
    content,
    branch: opts.branch,
  });
  if (!put.ok) {
    throw new Error(
      `GitHub Contents API ${put.status}: ${put.data?.message || JSON.stringify(put.data).slice(0, 200)}`,
    );
  }

  // Notify workflow with path only (no CSV replay) when possible.
  await githubJson(opts.token, "POST", `/repos/${opts.repo}/dispatches`, {
    event_type: "human-eval-submit",
    client_payload: {
      rater: opts.rater,
      scored: opts.scored,
      path: rel,
      target_ref: opts.branch,
    },
  }).catch(() => null);

  return { path: rel };
}

export async function OPTIONS(request: Request) {
  const origin = request.headers.get("origin");
  if (origin && !isAllowedOrigin(origin)) {
    return new Response(null, { status: 403 });
  }
  return new Response(null, {
    status: 204,
    headers: corsHeaders(origin),
  });
}

export async function POST(request: Request) {
  const origin = request.headers.get("origin");
  // Browsers send Origin; require allowlisted origin for browser posts.
  if (origin && !isAllowedOrigin(origin)) {
    return json(403, { ok: false, error: "origin not allowed" }, null);
  }

  const ip = clientIp(request);
  if (!rateLimit(ip)) {
    return json(429, { ok: false, error: "rate limit exceeded; try again later" }, origin);
  }

  const expectedSecret = (process.env.HUMAN_EVAL_SUBMIT_SECRET || "").trim();
  if (!expectedSecret) {
    return json(
      503,
      {
        ok: false,
        error: "HUMAN_EVAL_SUBMIT_SECRET not configured on ingest host",
        sample: true,
      },
      origin,
    );
  }
  const provided =
    (request.headers.get(SUBMIT_SECRET_HEADER) || "").trim() ||
    (request.headers.get("X-Echo-Submit-Secret") || "").trim();
  if (!provided || !secretsMatch(provided, expectedSecret)) {
    return json(401, { ok: false, error: "unauthorized" }, origin);
  }

  let body: Body;
  try {
    body = (await request.json()) as Body;
  } catch {
    return json(400, { ok: false, error: "invalid JSON" }, origin);
  }

  if ((body.website || "").trim()) {
    return json(400, { ok: false, error: "Submission blocked." }, origin);
  }

  const csv = String(body.csv || "").trim();
  if (!csv) {
    return json(400, { ok: false, error: "scores csv required" }, origin);
  }
  if (Buffer.byteLength(csv, "utf8") > MAX_CSV_BYTES) {
    return json(413, { ok: false, error: "csv too large" }, origin);
  }
  if (!looksLikeCsv(csv)) {
    return json(400, { ok: false, error: "csv missing expected header" }, origin);
  }

  const rater = String(body.rater || "anonymous").trim().slice(0, 80) || "anonymous";
  const scored = String(body.scored || "").trim().slice(0, 32);
  const token = (process.env.OPENREVIEW_INGEST_TOKEN || "").trim();
  const repo = (process.env.OPENREVIEW_REPO || DEFAULT_REPO).trim();
  const branch = (process.env.OPENREVIEW_BRANCH || DEFAULT_BRANCH).trim();

  if (!token) {
    return json(
      503,
      {
        ok: false,
        error: "OPENREVIEW_INGEST_TOKEN not configured on ingest host",
        sample: true,
      },
      origin,
    );
  }

  try {
    const { path } = await commitCsv({ token, repo, branch, rater, scored, csv });
    return json(200, { ok: true, path, branch, repo }, origin);
  } catch (err) {
    const message = err instanceof Error ? err.message : String(err);
    return json(500, { ok: false, error: `repo commit failed: ${message}` }, origin);
  }
}
