// Types mirroring the fixed HTTP contract v0.1.1. Do not add fields.

export interface ErrorBody {
  code: string;
  message: string;
}

export type Envelope<T> =
  | { success: true; data: T; error: null }
  | { success: false; data: null; error: ErrorBody };

export interface RegisterData {
  user_id: number;
  username: string;
  created_at: string;
}

export interface User {
  user_id: number;
  username: string;
}

export interface Chat {
  chat_id: number;
  question: string;
  answer: string;
  created_at: string;
}

export interface ChatPage {
  items: Chat[];
  next_cursor: number | null;
}

export interface Credentials {
  username: string;
  password: string;
}
