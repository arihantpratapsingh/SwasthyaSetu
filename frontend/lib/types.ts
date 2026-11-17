export type Language = "English" | "Hindi" | "Punjabi";

export interface Source {
  title: string;
  organization: string;
  publication_date: string;
  url: string;
}

export interface ChatResponse {
  answer: string;
  sources: Source[];
  evidence_status: string;
  language: string;
}

export type ChatRole = "user" | "assistant";

export interface ChatMessageModel {
  id: string;
  role: ChatRole;
  content: string;
  sources?: Source[];
  evidenceStatus?: string;
  error?: boolean;
  /** The original question, kept so a failed answer can be retried. */
  retryPrompt?: string;
}

export type EvidenceTone = "verified" | "caution" | "insufficient" | "unknown";

export interface EvidenceMeta {
  label: string;
  tone: EvidenceTone;
}
