import { ChatResponseMeta, ProductCardItem } from "../../lib/api";

export type ChatMessage = {
  id: string;
  role: "user" | "assistant";
  text: string;
  products?: ProductCardItem[];
  responseType?: string;
  meta?: ChatResponseMeta | null;
  uploadedImagePreviewUrl?: string | null;
};