import { useState } from "react";
import { submitQuote } from "./api.js";

const SERVICE_TYPES = [
  { value: "translation", label: "Standard translation" },
  { value: "certified", label: "Certified translation" },
  { value: "localization", label: "Website / software localization" },
  { value: "proofreading", label: "Proofreading & editing" },
  { value: "interpreting", label: "Interpreting" },
];

const EMPTY = {
  full_name: "",
  email: "",
  company: "",
  service_type: "translation",
  source_language: "",
  target_language: "",
  word_count: "",
  deadline: "",
  message: "",
};

export default function QuoteForm() {
  const [values, setValues] = useState(EMPTY);
  const [file, setFile] = useState(null);
  const [errors, setErrors] = useState({});
  const [submitting, setSubmitting] = useState(false);
  const [success, setSuccess] = useState(null);

  function update(field) {
    return (e) => setValues((v) => ({ ...v, [field]: e.target.value }));
  }

  async function handleSubmit(e) {
    e.preventDefault();
    setSubmitting(true);
    setErrors({});

    const formData = new FormData();
    Object.entries(values).forEach(([k, val]) => {
      if (val !== "") formData.append(k, val);
    });
    if (file) formData.append("document", file);

    const result = await submitQuote(formData);
    setSubmitting(false);

    if (result.ok) {
      setSuccess(result.data);
      setValues(EMPTY);
      setFile(null);
    } else {
      setErrors(result.errors);
    }
  }

  if (success) {
    return (
      <div className="card success-card">
        <div className="success-check">✓</div>
        <h2>Quote request received</h2>
        <p>
          Thanks, {success.full_name.split(" ")[0]}. Your request (ref&nbsp;
          <strong>#{success.id}</strong>) is in our queue — we&apos;ll email a
          quote to <strong>{success.email}</strong> within one business day.
        </p>
        <button className="btn-secondary" onClick={() => setSuccess(null)}>
          Submit another request
        </button>
      </div>
    );
  }

  return (
    <form className="card quote-form" onSubmit={handleSubmit} noValidate>
      <h2>Request a quote</h2>
      <FormError errors={errors} field="non_field_errors" />

      <div className="grid-2">
        <Field label="Full name" required errors={errors} field="full_name">
          <input value={values.full_name} onChange={update("full_name")} required />
        </Field>
        <Field label="Email" required errors={errors} field="email">
          <input type="email" value={values.email} onChange={update("email")} required />
        </Field>
      </div>

      <Field label="Company (optional)" errors={errors} field="company">
        <input value={values.company} onChange={update("company")} />
      </Field>

      <Field label="Service" required errors={errors} field="service_type">
        <select value={values.service_type} onChange={update("service_type")}>
          {SERVICE_TYPES.map((s) => (
            <option key={s.value} value={s.value}>
              {s.label}
            </option>
          ))}
        </select>
      </Field>

      <div className="grid-2">
        <Field label="From language" required errors={errors} field="source_language">
          <input
            value={values.source_language}
            onChange={update("source_language")}
            placeholder="e.g. French"
            required
          />
        </Field>
        <Field label="To language" required errors={errors} field="target_language">
          <input
            value={values.target_language}
            onChange={update("target_language")}
            placeholder="e.g. English"
            required
          />
        </Field>
      </div>

      <div className="grid-2">
        <Field label="Word count (optional)" errors={errors} field="word_count">
          <input
            type="number"
            min="0"
            value={values.word_count}
            onChange={update("word_count")}
            placeholder="e.g. 1200"
          />
        </Field>
        <Field label="Deadline (optional)" errors={errors} field="deadline">
          <input type="date" value={values.deadline} onChange={update("deadline")} />
        </Field>
      </div>

      <Field label="Project details" errors={errors} field="message">
        <textarea
          rows={4}
          value={values.message}
          onChange={update("message")}
          placeholder="Describe the document, tone, or any special requirements."
        />
      </Field>

      <Field label="Attach document (optional)" errors={errors} field="document">
        <input
          type="file"
          accept=".pdf,.doc,.docx,.txt,.odt,.rtf"
          onChange={(e) => setFile(e.target.files[0] || null)}
        />
        <small className="hint">
          PDF, DOC, DOCX, TXT, ODT or RTF — up to 10&nbsp;MB. Describe the job or
          attach a file (at least one is required).
        </small>
      </Field>

      <button className="btn-primary" type="submit" disabled={submitting}>
        {submitting ? "Sending…" : "Request my quote"}
      </button>
    </form>
  );
}

function Field({ label, required, children, errors, field }) {
  return (
    <label className="field">
      <span className="field-label">
        {label}
        {required && <span className="req">*</span>}
      </span>
      {children}
      <FormError errors={errors} field={field} />
    </label>
  );
}

function FormError({ errors, field }) {
  const msg = errors?.[field];
  if (!msg) return null;
  const text = Array.isArray(msg) ? msg.join(" ") : String(msg);
  return <span className="field-error">{text}</span>;
}
