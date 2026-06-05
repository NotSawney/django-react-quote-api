const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || "http://localhost:8000/api";

/**
 * Submit a quote request as multipart/form-data (so a file can ride along).
 * Returns { ok: true, data } on success, or { ok: false, errors } where
 * `errors` is DRF's field→messages object, ready to render next to inputs.
 */
export async function submitQuote(formData) {
  let response;
  try {
    response = await fetch(`${API_BASE_URL}/quotes/`, {
      method: "POST",
      body: formData, // browser sets the multipart boundary header itself
    });
  } catch {
    return {
      ok: false,
      errors: { non_field_errors: ["Network error — is the API running?"] },
    };
  }

  if (response.ok) {
    return { ok: true, data: await response.json() };
  }

  // 400 → DRF validation errors; anything else → a generic message.
  if (response.status === 400) {
    return { ok: false, errors: await response.json() };
  }
  return {
    ok: false,
    errors: { non_field_errors: [`Unexpected error (${response.status}).`] },
  };
}
