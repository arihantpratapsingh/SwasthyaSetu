"use client";

import { useCallback, useEffect, useRef, useState } from "react";
import { ArrowUp, Loader2, RotateCcw, Sparkles } from "lucide-react";
import { sendMessage, ApiError } from "@/lib/api";
import { cn, newId } from "@/lib/utils";
import type { ChatMessageModel, Language } from "@/lib/types";
import { useLanguage } from "./LanguageProvider";
import ChatMessage from "./ChatMessage";
import MedicalDisclaimer from "./MedicalDisclaimer";

const SUGGESTIONS = [
  "What is dengue?",
  "How does malaria spread?",
  "What are the symptoms of tuberculosis?",
  "How can I prevent seasonal diseases?",
  "What is the importance of vaccination?",
];

const LANGUAGES: Language[] = ["English", "Hindi", "Punjabi"];

const WELCOME: ChatMessageModel = {
  id: "welcome",
  role: "assistant",
  content:
    "Namaste. I'm SwasthyaSetu. Ask me a public health question and I'll answer using verified WHO and Government of India sources. If my knowledge base can't support an answer, I'll tell you that instead of guessing.",
};

export default function Chatbot() {
  const { language, setLanguage } = useLanguage();
  const [messages, setMessages] = useState<ChatMessageModel[]>([WELCOME]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [validation, setValidation] = useState<string | null>(null);

  const scrollRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLInputElement>(null);

  const scrollToBottom = useCallback(() => {
    const el = scrollRef.current;
    if (el) {
      el.scrollTo({ top: el.scrollHeight, behavior: "smooth" });
    }
  }, []);

  useEffect(() => {
    scrollToBottom();
  }, [messages, loading, scrollToBottom]);

  const ask = useCallback(
    async (raw: string) => {
      const question = raw.trim();

      if (!question) {
        setValidation("Please type a question before sending.");
        inputRef.current?.focus();
        return;
      }
      if (question.length > 1000) {
        setValidation("Please keep your question under 1000 characters.");
        return;
      }
      if (loading) return;

      setValidation(null);
      setInput("");

      const userMessage: ChatMessageModel = {
        id: newId(),
        role: "user",
        content: question,
      };

      setMessages((prev) => [...prev, userMessage]);
      setLoading(true);

      try {
        const res = await sendMessage(question, language);
        setMessages((prev) => [
          ...prev,
          {
            id: newId(),
            role: "assistant",
            content: res.answer,
            sources: res.sources,
            evidenceStatus: res.evidence_status,
          },
        ]);
      } catch (err) {
        const message =
          err instanceof ApiError
            ? err.message
            : "Something went wrong while contacting the service.";
        setMessages((prev) => [
          ...prev,
          {
            id: newId(),
            role: "assistant",
            content: message,
            error: true,
            retryPrompt: question,
          },
        ]);
      } finally {
        setLoading(false);
        inputRef.current?.focus();
      }
    },
    [language, loading]
  );

  const clearConversation = () => {
    setMessages([WELCOME]);
    setValidation(null);
    setInput("");
    inputRef.current?.focus();
  };

  return (
    <section id="chatbot" className="relative scroll-mt-24 py-20 sm:py-24">
      <div
        className="pointer-events-none absolute inset-x-0 top-1/3 -z-10 mx-auto h-72 max-w-3xl rounded-full bg-emerald/10 blur-[100px]"
        aria-hidden="true"
      />

      <div className="section-shell">
        <div className="mx-auto max-w-3xl text-center">
          <span className="eyebrow">
            <Sparkles className="h-3.5 w-3.5 text-emerald" aria-hidden="true" />
            Live assistant
          </span>
          <h2 className="mt-5 font-display text-3xl font-semibold leading-[1.15] tracking-tight text-charcoal sm:text-[2.6rem]">
            Ask SwasthyaSetu
          </h2>
          <p className="mx-auto mt-4 max-w-xl text-[15px] leading-relaxed text-charcoal/65">
            Your public health awareness assistant, powered by verified
            information.
          </p>
        </div>

        <div className="mx-auto mt-12 max-w-3xl">
          <div className="chrome-border overflow-hidden rounded-4xl bg-white shadow-ambient">
            {/* Toolbar */}
            <div className="flex flex-col gap-3 border-b border-chrome/50 bg-offwhite/60 px-4 py-3 sm:flex-row sm:items-center sm:justify-between sm:px-5">
              <div
                role="radiogroup"
                aria-label="Answer language"
                className="flex items-center gap-1 rounded-full border border-chrome/60 bg-white p-1"
              >
                {LANGUAGES.map((lang) => (
                  <button
                    key={lang}
                    type="button"
                    role="radio"
                    aria-checked={language === lang}
                    onClick={() => setLanguage(lang)}
                    className={cn(
                      "rounded-full px-3 py-1.5 text-[12.5px] font-semibold transition-colors",
                      language === lang
                        ? "bg-emerald-deep text-white"
                        : "text-charcoal/60 hover:text-charcoal"
                    )}
                  >
                    {lang === "Hindi"
                      ? "हिन्दी"
                      : lang === "Punjabi"
                        ? "ਪੰਜਾਬੀ"
                        : "English"}
                  </button>
                ))}
              </div>

              <button
                type="button"
                onClick={clearConversation}
                className="inline-flex items-center justify-center gap-1.5 rounded-full border border-chrome/60 bg-white px-3.5 py-1.5 text-[12.5px] font-medium text-charcoal/65 transition-colors hover:text-charcoal"
              >
                <RotateCcw className="h-3.5 w-3.5" aria-hidden="true" />
                Clear conversation
              </button>
            </div>

            {/* Conversation */}
            <div
              ref={scrollRef}
              className="chat-scroll h-[26rem] space-y-5 overflow-y-auto px-4 py-6 sm:h-[30rem] sm:px-6"
              role="log"
              aria-live="polite"
              aria-label="Conversation with SwasthyaSetu"
            >
              {messages.map((message) => (
                <ChatMessage
                  key={message.id}
                  message={message}
                  onRetry={ask}
                />
              ))}

              {loading && (
                <div className="flex items-center gap-3">
                  <span className="hidden h-8 w-8 shrink-0 items-center justify-center rounded-full bg-emerald-deep text-white sm:inline-flex">
                    <Sparkles className="h-4 w-4" aria-hidden="true" />
                  </span>
                  <div className="inline-flex items-center gap-2 rounded-2xl rounded-bl-md border border-chrome/60 bg-white px-4 py-3">
                    <Loader2
                      className="h-3.5 w-3.5 animate-spin text-emerald"
                      aria-hidden="true"
                    />
                    <span className="text-[13px] text-charcoal/55">
                      Searching verified sources…
                    </span>
                  </div>
                </div>
              )}
            </div>

            {/* Suggestions */}
            <div className="border-t border-chrome/50 bg-offwhite/40 px-4 pb-1 pt-4 sm:px-6">
              <p className="mb-2.5 text-[10.5px] font-semibold uppercase tracking-[0.14em] text-charcoal/40">
                Try asking
              </p>
              <div className="flex flex-wrap gap-2">
                {SUGGESTIONS.map((q) => (
                  <button
                    key={q}
                    type="button"
                    onClick={() => ask(q)}
                    disabled={loading}
                    className="rounded-full border border-chrome/70 bg-white px-3.5 py-1.5 text-[12.5px] text-charcoal/70 transition-all hover:-translate-y-0.5 hover:border-emerald/40 hover:text-emerald-deep disabled:cursor-not-allowed disabled:opacity-50"
                  >
                    {q}
                  </button>
                ))}
              </div>
            </div>

            {/* Composer */}
            <form
              onSubmit={(e) => {
                e.preventDefault();
                ask(input);
              }}
              className="border-t border-chrome/50 bg-white p-4 sm:p-5"
            >
              <div className="flex items-end gap-2">
                <label htmlFor="chat-input" className="sr-only">
                  Ask a public health question
                </label>
                <input
                  id="chat-input"
                  ref={inputRef}
                  type="text"
                  value={input}
                  onChange={(e) => {
                    setInput(e.target.value);
                    if (validation) setValidation(null);
                  }}
                  placeholder="Ask a public health question…"
                  maxLength={1000}
                  autoComplete="off"
                  aria-invalid={validation ? true : undefined}
                  aria-describedby={validation ? "chat-validation" : undefined}
                  className="h-12 w-full rounded-full border border-chrome/70 bg-offwhite/60 px-5 text-[14px] text-charcoal placeholder:text-charcoal/35 focus:border-emerald/60 focus:bg-white focus:outline-none focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-emerald"
                />
                <button
                  type="submit"
                  disabled={loading || !input.trim()}
                  aria-label="Send question"
                  className="inline-flex h-12 w-12 shrink-0 items-center justify-center rounded-full bg-emerald-deep text-white transition-all hover:bg-emerald disabled:cursor-not-allowed disabled:opacity-40"
                >
                  {loading ? (
                    <Loader2 className="h-4 w-4 animate-spin" aria-hidden="true" />
                  ) : (
                    <ArrowUp className="h-4 w-4" aria-hidden="true" />
                  )}
                </button>
              </div>

              {validation && (
                <p
                  id="chat-validation"
                  role="alert"
                  className="mt-2 pl-5 text-[12px] font-medium text-red-700"
                >
                  {validation}
                </p>
              )}
            </form>
          </div>

          <MedicalDisclaimer />
        </div>
      </div>
    </section>
  );
}
