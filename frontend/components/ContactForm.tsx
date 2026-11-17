"use client";

import { useState } from "react";
import { Send, CheckCircle2 } from "lucide-react";

const CONTACT_EMAIL = "SwasthyaSetu@gmail.com";

interface Fields {
  name: string;
  email: string;
  subject: string;
  message: string;
}

const EMPTY: Fields = { name: "", email: "", subject: "", message: "" };

type Errors = Partial<Record<keyof Fields, string>>;

function validate(values: Fields): Errors {
  const errors: Errors = {};

  if (!values.name.trim()) {
    errors.name = "Please enter your full name.";
  } else if (values.name.trim().length < 2) {
    errors.name = "Your name looks too short.";
  }

  if (!values.email.trim()) {
    errors.email = "Please enter your email address.";
  } else if (!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(values.email.trim())) {
    errors.email = "Please enter a valid email address.";
  }

  if (!values.subject.trim()) {
    errors.subject = "Please add a subject.";
  }

  if (!values.message.trim()) {
    errors.message = "Please write a message.";
  } else if (values.message.trim().length < 10) {
    errors.message = "Please add a little more detail (at least 10 characters).";
  }

  return errors;
}

export default function ContactForm() {
  const [values, setValues] = useState<Fields>(EMPTY);
  const [errors, setErrors] = useState<Errors>({});
  const [handoff, setHandoff] = useState(false);

  const update = (field: keyof Fields, value: string) => {
    setValues((prev) => ({ ...prev, [field]: value }));
    setErrors((prev) => ({ ...prev, [field]: undefined }));
    setHandoff(false);
  };

  const onSubmit = (event: React.FormEvent<HTMLFormElement>) => {
    event.preventDefault();

    const found = validate(values);
    setErrors(found);

    if (Object.keys(found).length > 0) {
      const first = Object.keys(found)[0];
      document.getElementById(`contact-${first}`)?.focus();
      return;
    }

    // No mail-sending service is configured for this project, so we hand the
    // message to the user's own email client rather than pretending it was sent.
    const body = `Name: ${values.name}\nEmail: ${values.email}\n\n${values.message}`;
    const href = `mailto:${CONTACT_EMAIL}?subject=${encodeURIComponent(
      values.subject
    )}&body=${encodeURIComponent(body)}`;

    window.location.href = href;
    setHandoff(true);
  };

  const fieldClass = (field: keyof Fields) =>
    [
      "h-12 w-full rounded-xl border bg-white px-4 text-[14px] text-charcoal placeholder:text-charcoal/35 transition-colors focus:outline-none focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-emerald",
      errors[field]
        ? "border-red-300 focus:border-red-400"
        : "border-chrome/70 focus:border-emerald/60",
    ].join(" ");

  return (
    <form onSubmit={onSubmit} noValidate className="space-y-4">
      <div className="grid gap-4 sm:grid-cols-2">
        <div>
          <label
            htmlFor="contact-name"
            className="mb-1.5 block text-[12.5px] font-semibold text-charcoal/70"
          >
            Full name
          </label>
          <input
            id="contact-name"
            name="name"
            type="text"
            value={values.name}
            onChange={(e) => update("name", e.target.value)}
            placeholder="Your name"
            aria-invalid={errors.name ? true : undefined}
            aria-describedby={errors.name ? "error-name" : undefined}
            className={fieldClass("name")}
          />
          {errors.name && (
            <p id="error-name" role="alert" className="mt-1.5 text-[12px] text-red-700">
              {errors.name}
            </p>
          )}
        </div>

        <div>
          <label
            htmlFor="contact-email"
            className="mb-1.5 block text-[12.5px] font-semibold text-charcoal/70"
          >
            Email address
          </label>
          <input
            id="contact-email"
            name="email"
            type="email"
            value={values.email}
            onChange={(e) => update("email", e.target.value)}
            placeholder="you@example.com"
            aria-invalid={errors.email ? true : undefined}
            aria-describedby={errors.email ? "error-email" : undefined}
            className={fieldClass("email")}
          />
          {errors.email && (
            <p id="error-email" role="alert" className="mt-1.5 text-[12px] text-red-700">
              {errors.email}
            </p>
          )}
        </div>
      </div>

      <div>
        <label
          htmlFor="contact-subject"
          className="mb-1.5 block text-[12.5px] font-semibold text-charcoal/70"
        >
          Subject
        </label>
        <input
          id="contact-subject"
          name="subject"
          type="text"
          value={values.subject}
          onChange={(e) => update("subject", e.target.value)}
          placeholder="What is this about?"
          aria-invalid={errors.subject ? true : undefined}
          aria-describedby={errors.subject ? "error-subject" : undefined}
          className={fieldClass("subject")}
        />
        {errors.subject && (
          <p id="error-subject" role="alert" className="mt-1.5 text-[12px] text-red-700">
            {errors.subject}
          </p>
        )}
      </div>

      <div>
        <label
          htmlFor="contact-message"
          className="mb-1.5 block text-[12.5px] font-semibold text-charcoal/70"
        >
          Message
        </label>
        <textarea
          id="contact-message"
          name="message"
          rows={5}
          value={values.message}
          onChange={(e) => update("message", e.target.value)}
          placeholder="Tell us how we can help…"
          aria-invalid={errors.message ? true : undefined}
          aria-describedby={errors.message ? "error-message" : undefined}
          className={[
            "w-full resize-y rounded-xl border bg-white px-4 py-3 text-[14px] text-charcoal placeholder:text-charcoal/35 transition-colors focus:outline-none focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-emerald",
            errors.message
              ? "border-red-300 focus:border-red-400"
              : "border-chrome/70 focus:border-emerald/60",
          ].join(" ")}
        />
        {errors.message && (
          <p id="error-message" role="alert" className="mt-1.5 text-[12px] text-red-700">
            {errors.message}
          </p>
        )}
      </div>

      <div className="flex flex-col gap-3 pt-1 sm:flex-row sm:items-center">
        <button type="submit" className="btn-primary">
          Send message
          <Send className="h-4 w-4" aria-hidden="true" />
        </button>
        <p className="text-[12px] leading-relaxed text-charcoal/50">
          Opens your email app with the message ready to send.
        </p>
      </div>

      {handoff && (
        <div
          role="status"
          className="flex items-start gap-2.5 rounded-xl border border-emerald/30 bg-emerald-mint/50 p-3.5"
        >
          <CheckCircle2
            className="mt-0.5 h-4 w-4 shrink-0 text-emerald-deep"
            aria-hidden="true"
          />
          <p className="text-[12.5px] leading-relaxed text-emerald-deep">
            Your email app should have opened with the message filled in. It has
            not been sent yet — press send there to deliver it to{" "}
            {CONTACT_EMAIL}. If nothing opened, email us directly at that
            address.
          </p>
        </div>
      )}
    </form>
  );
}
