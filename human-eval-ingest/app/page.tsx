export default function Page() {
  return (
    <main>
      <h1>ECHO human-eval ingest</h1>
      <p>
        POST JSON to <code>/api/human-eval</code> with{" "}
        <code>rater</code>, <code>scored</code>, and <code>csv</code>. Saves into{" "}
        <code>238Plutonium/openreview</code> via the GitHub API (no local{" "}
        <code>gh</code> CLI).
      </p>
      <p>Raters should use the public survey sheet, not this page.</p>
    </main>
  );
}
