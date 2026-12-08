/** Structured user-facing error: `{code, message, path}` (SEMANTICS §9). */
export class SpecError extends Error {
  readonly code: string;
  readonly message: string;
  readonly path: string;

  constructor(code: string, message: string, path: string = "") {
    super(`${code}: ${message}` + (path ? ` (at ${path})` : ""));
    this.name = "SpecError";
    this.code = code;
    this.message = message;
    this.path = path;
  }

  asDict(): { code: string; message: string; path: string } {
    return { code: this.code, message: this.message, path: this.path };
  }
}
