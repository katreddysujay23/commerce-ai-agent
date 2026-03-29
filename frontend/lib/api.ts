export type ProductCardItem = {
  id: string;
  title: string;
  brand: string;
  category: string;
  price: number;
  currency: string;
  rating: number;
  color?: string;
  image_path?: string;
  image_url?: string;
  imageUrl?: string;
};

export type ChatContext = {
  last_intent?: string | null;
  last_query?: string | null;
  last_category?: string | null;
  last_filters?: Record<string, unknown>;
  last_product_ids?: string[];
  last_source_type?: "text" | "image" | null;
};

export type ChatResponseMeta = {
  mode:
    | "general_chat"
    | "recommendation"
    | "image_search"
    | "refinement"
    | "comparison"
    | "clarification"
    | "error";
  title: string;
  category?: string | null;
  applied_filters: string[];
  result_count: number;
  source_type?: "text" | "image" | null;
  fallback_used: boolean;
  fallback_reason?: string | null;
  based_on_previous_results: boolean;
};

export type ChatApiResponse = {
  message: string;
  response_type: string;
  products?: ProductCardItem[];
  context?: ChatContext | null;
  meta?: ChatResponseMeta | null;
};

export type SendChatParams = {
  message: string;
  context?: ChatContext | null;
  image?: File | null;
};

export const API_BASE_URL =
  process.env.NEXT_PUBLIC_API_BASE_URL?.replace(/\/$/, "") || "http://localhost:8000";

function normalizeCatalogImagePath(rawImageUrl: string): string {
  const normalized = rawImageUrl.replace(/\\/g, "/").trim();

  if (normalized.includes("/product_images/")) {
    return normalized.split("/product_images/")[1] ?? "";
  }

  if (normalized.startsWith("product_images/")) {
    return normalized.replace(/^product_images\//, "");
  }

  if (normalized.startsWith("data/product_images/")) {
    return normalized.replace(/^data\/product_images\//, "");
  }

  return normalized.replace(/^\/+/, "");
}

export function resolveProductImageUrl(product: ProductCardItem): string {
  const rawImageUrl = product.image_path || product.image_url || product.imageUrl;

  if (!rawImageUrl) {
    return "https://placehold.co/400x320?text=Product";
  }

  if (rawImageUrl.startsWith("http://") || rawImageUrl.startsWith("https://")) {
    return rawImageUrl;
  }

  if (rawImageUrl.startsWith("/static/product-images/")) {
    return `${API_BASE_URL}${rawImageUrl}`;
  }

  const relativeCatalogPath = normalizeCatalogImagePath(rawImageUrl);

  if (!relativeCatalogPath) {
    return "https://placehold.co/400x320?text=Product";
  }

  return `${API_BASE_URL}/static/product-images/${relativeCatalogPath}`;
}

export async function sendChatMessage({
  message,
  context,
  image,
}: SendChatParams): Promise<ChatApiResponse> {
  let response: Response;

  if (image) {
    const formData = new FormData();
    formData.append("message", message);

    if (context) {
      formData.append("context", JSON.stringify(context));
    }

    formData.append("image", image);

    response = await fetch(`${API_BASE_URL}/api/chat`, {
      method: "POST",
      body: formData,
    });
  } else {
    response = await fetch(`${API_BASE_URL}/api/chat`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        message,
        context,
      }),
    });
  }

  if (!response.ok) {
    let errorMessage = "Failed to get response from commerce assistant.";

    try {
      const errorBody = await response.json();
      if (typeof errorBody.detail === "string" && errorBody.detail.trim()) {
        errorMessage = errorBody.detail;
      }
    } catch {
      // keep fallback
    }

    throw new Error(errorMessage);
  }

  return (await response.json()) as ChatApiResponse;
}