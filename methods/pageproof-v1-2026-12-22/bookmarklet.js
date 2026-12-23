// PageProof bookmarklet — readable source.
// The single-line form lives in bookmarklet.txt; install by creating a
// bookmark whose URL is the contents of bookmarklet.txt.
// On any page, clicking it captures the page's canonical text
// (document.body.innerText, CRLF -> LF, trimmed), computes its SHA-256,
// and downloads a pageproof/receipt/1 JSON file.
(async () => {
  const T = (document.body ? document.body.innerText : "")
    .replace(/\r\n/g, "\n")
    .trim();
  const B = await crypto.subtle.digest(
    "SHA-256",
    new TextEncoder().encode(T)
  );
  const H = Array.from(new Uint8Array(B))
    .map((x) => x.toString(16).padStart(2, "0"))
    .join("");
  const R = {
    schema: "pageproof/receipt/1",
    url: location.href,
    fetched_at: new Date().toISOString(),
    capture_method: "bookmarklet-innerText",
    text_sha256: H,
    text: T,
    anchor: null,
  };
  const A = document.createElement("a");
  A.href = URL.createObjectURL(
    new Blob([JSON.stringify(R, null, 2)], { type: "application/json" })
  );
  A.download = "pageproof-receipt.json";
  document.body.appendChild(A);
  A.click();
  A.remove();
  window.prompt(
    "PageProof receipt downloaded. SHA-256 of canonical text:",
    H
  );
})();
