/**
 * Durable human-eval ingest.
 * Commits CSV via GitHub Contents API (no `gh` CLI).
 * Optionally fires repository_dispatch for human-eval-ingest.yml.
 *
 * Env (Cursor Secrets / host):
 *   OPENREVIEW_INGEST_TOKEN — fine-grained PAT with Contents: Write on openreview
 *   OPENREVIEW_REPO — default 238Plutonium/openreview
 *   OPENREVIEW_BRANCH — default cursor/llama33-ovh-bakeoff-22b0
 */

export const runtime = "nodejs";

const DEFAULT_REPO = "238Plutonium/openreview";
const DEFAULT_BRANCH = "cursor/llama33-ovh-bakeoff-22b0";
const MAX_CSV_BYTES = 200_000;

type Body = {
  rater?: string;
  scored?: string;
  csv?: string;
  website?: string; // honeypot
};

function corsHeaders(origin: string | null): HeadersInit {
  const allowed = [
    "https://238plutonium.github.io",
    "http://127.0.0.1",
    "http://localhost",
  ];
  let allow = "https://238plutonium.github.io";
  if (origin) {
    if (
      allowed.some((a) => origin === a || origin.startsWith(a + ":")) ||
      origin.endsWith(".github.io")
    ) {
      allow = origin;
    }
  }
  return {
    "Access-Control-Allow-Origin": allow,
    "Access-Control-Allow-Methods": "POST, OPTIONS",
    "Access-Control-Allow-Headers": "Content-Type, Accept, ngrok-skip-browser-warning",
    "Access-Control-Max-Age": "86400",
    "Cache-Control": "no-store",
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

function safeRater(raw: string): string {
  const cleaned = raw.replace(/[^A-Za-z0-9._-]+/g, "_").replace(/^_+|_+$/g, "");
  return (cleaned.slice(0, 40) || "anonymous");
}

function looksLikeCsv(csv: string): boolean {
  const first = csv.split(/\r?\n/).find((l) => l.trim()) || "";
  return /item_num/i.test(first) && /rater_id/i.test(first);
}

async function githubJson(
  token: string,
  method: string,
  path: string,
  body?: unknown,
): Promise<{ ok: boolean; status: number; data: any }> {
  const resp = await fetch(`https://api.github.com${path}`, {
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
  const ts = new Date().toISOString().replace(/[-:]/g, "").replace(/\.\d+Z$/, "Z");
  const safe = safeRater(opts.rater);
  const rel = `evaluation/human_eval/submissions/${ts}_${safe}.csv`;
  const content = Buffer.from(opts.csv.endsWith("\n") ? opts.csv : opts.csv + "\n", "utf8").toString(
    "base64",
  );

  // Create-or-update via Contents API (no local git / gh CLI).
  const put = await githubJson(opts.token, "PUT", `/repos/${opts.repo}/contents/${rel}`, {
    message: `Add human-eval submission from ${safe}`,
    content,
    branch: opts.branch,
  });
  if (!put.ok) {
    throw new Error(
      `GitHub Contents API ${put.status}: ${put.data?.message || JSON.stringify(put.data).slice(0, 200)}`,
    );
  }

  // Best-effort meta sidecar + repository_dispatch (workflow must exist on default branch).
  const metaRel = rel.replace(/\.csv$/, ".json");
  const meta = {
    rater: opts.rater,
    scored: opts.scored,
    source: "human-eval-ingest",
    submitted_at_utc: ts,
    path: rel,
  };
  await githubJson(opts.token, "PUT", `/repos/${opts.repo}/contents/${metaRel}`, {
    message: `Add human-eval meta for ${safe}`,
    content: Buffer.from(JSON.stringify(meta, null, 2) + "\n", "utf8").toString("base64"),
    branch: opts.branch,
  }).catch(() => null);

  await githubJson(opts.token, "POST", `/repos/${opts.repo}/dispatches`, {
    event_type: "human-eval-submit",
    client_payload: {
      rater: opts.rater,
      scored: opts.scored,
      csv: opts.csv.slice(0, 100_000),
      target_ref: opts.branch,
      path: rel,
    },
  }).catch(() => null);

  return { path: rel };
}

export async function OPTIONS(request: Request) {
  return new Response(null, {
    status: 204,
    headers: corsHeaders(request.headers.get("origin")),
  });
}

export async function POST(request: Request) {
  const origin = request.headers.get("origin");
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
    // Local / unpublished fallback — do not pretend success.
    return json(
      503,
      {
        ok: false,
        error:
          "OPENREVIEW_INGEST_TOKEN not configured on ingest host (set via Cursor Secrets; never paste into chat).",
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
