import type { ChatResponse, Language } from "./types";

export const API_BASE_URL =
  process.env.NEXT_PUBLIC_API_URL?.replace(/\/$/, "") || "http://127.0.0.1:8000";

const REQUEST_TIMEOUT_MS = 60_000;

export class ApiError extends Error {
  constructor(message: string) {
    super(message);
    this.name = "ApiError";
  }
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), REQUEST_TIMEOUT_MS);

  try {
    const res = await fetch(`${API_BASE_URL}${path}`, {
      ...init,
      signal: controller.signal,
      headers: {
        "Content-Type": "application/json",
        ...(init?.headers || {}),
      },
      cache: "no-store",
    });

    if (!res.ok) {
      let detail = `Request failed (${res.status})`;
      try {
        const body = await res.json();
        if (body?.detail && typeof body.detail === "string") {
          detail = body.detail;
        }
      } catch {
        // Response was not JSON; keep the status-based message.
      }
      throw new ApiError(detail);
    }

    return (await res.json()) as T;
  } catch (err) {
    if (err instanceof ApiError) throw err;
    if (err instanceof DOMException && err.name === "AbortError") {
      throw new ApiError(
        "The request took too long to complete. Please try again."
      );
    }
    throw new ApiError(
      "Could not reach the SwasthyaSetu service. Please check that the backend is running and try again."
    );
  } finally {
    clearTimeout(timer);
  }
}

export async function sendMessage(
  message: string,
  language: Language
): Promise<ChatResponse> {
  return request<ChatResponse>("/api/chat", {
    method: "POST",
    body: JSON.stringify({ message, language }),
  });
}

export interface HealthResponse {
  status: string;
  documents_indexed: number;
  languages: string[];
}

export async function getHealth(): Promise<HealthResponse> {
  return request<HealthResponse>("/api/health", { method: "GET" });
}

export async function getSuggestions(): Promise<string[]> {
  const data = await request<{ questions: string[] }>("/api/suggestions", {
    method: "GET",
  });
  return data.questions;
}
