import { ChatResponseMeta } from "../../lib/api";
import { ProductCard } from "./product-card";
import { ChatMessage } from "./types";

type MessageBubbleProps = {
  message: ChatMessage;
};

const labelMap: Record<string, string> = {
  recommendation: "Recommendations",
  refinement: "Refined results",
  image_search: "Image matches",
  general_chat: "Assistant",
  error: "Error",
  clarification: "Clarification",
  chat: "Assistant",
};

function getResponseLabel(responseType?: string): string | null {
  if (!responseType) {
    return null;
  }

  return labelMap[responseType] ?? responseType.replaceAll("_", " ");
}

function prettyValue(value?: string | null): string {
  if (!value) {
    return "Not set";
  }

  return value.replaceAll("_", " ").replace(/\b\w/g, (char) => char.toUpperCase());
}

function shouldRenderMeta(meta: ChatResponseMeta | null | undefined): boolean {
  if (!meta) {
    return false;
  }

  return meta.mode !== "general_chat";
}

function MetaSection({ meta }: { meta: ChatResponseMeta }) {
  const hasAppliedFilters = meta.applied_filters.length > 0;
  const hasFallbackReason = Boolean(meta.fallback_used && meta.fallback_reason);

  return (
    <div className="mt-4 rounded-2xl border border-cyan-500/20 bg-cyan-500/5 p-4">
      <div className="mb-3 flex items-center justify-between gap-3">
        <p className="text-xs font-semibold uppercase tracking-[0.18em] text-cyan-300">
          Assistant decision summary
        </p>
        <span className="rounded-full border border-cyan-500/20 bg-slate-950/60 px-2.5 py-1 text-[10px] font-semibold uppercase tracking-[0.16em] text-cyan-200">
          {prettyValue(meta.mode)}
        </span>
      </div>

      <div className="grid gap-3 sm:grid-cols-2">
        <div className="rounded-2xl border border-slate-800 bg-slate-950/50 p-3">
          <p className="text-[11px] font-semibold uppercase tracking-[0.14em] text-slate-400">
            Title
          </p>
          <p className="mt-1 text-sm text-slate-100">{meta.title}</p>
        </div>

        <div className="rounded-2xl border border-slate-800 bg-slate-950/50 p-3">
          <p className="text-[11px] font-semibold uppercase tracking-[0.14em] text-slate-400">
            Category
          </p>
          <p className="mt-1 text-sm text-slate-100">{prettyValue(meta.category)}</p>
        </div>

        <div className="rounded-2xl border border-slate-800 bg-slate-950/50 p-3">
          <p className="text-[11px] font-semibold uppercase tracking-[0.14em] text-slate-400">
            Source
          </p>
          <p className="mt-1 text-sm text-slate-100">{prettyValue(meta.source_type)}</p>
        </div>

        <div className="rounded-2xl border border-slate-800 bg-slate-950/50 p-3">
          <p className="text-[11px] font-semibold uppercase tracking-[0.14em] text-slate-400">
            Result count
          </p>
          <p className="mt-1 text-sm text-slate-100">{meta.result_count}</p>
        </div>
      </div>

      <div className="mt-3 rounded-2xl border border-slate-800 bg-slate-950/50 p-3">
        <p className="text-[11px] font-semibold uppercase tracking-[0.14em] text-slate-400">
          Applied filters
        </p>
        {hasAppliedFilters ? (
          <div className="mt-2 flex flex-wrap gap-2">
            {meta.applied_filters.map((filterValue) => (
              <span
                key={filterValue}
                className="rounded-full border border-slate-700 bg-slate-900 px-2.5 py-1 text-xs text-slate-200"
              >
                {filterValue}
              </span>
            ))}
          </div>
        ) : (
          <p className="mt-2 text-sm text-slate-400">No explicit filters applied.</p>
        )}
      </div>

      <div className="mt-3 grid gap-3 sm:grid-cols-2">
        <div className="rounded-2xl border border-slate-800 bg-slate-950/50 p-3">
          <p className="text-[11px] font-semibold uppercase tracking-[0.14em] text-slate-400">
            Based on previous results
          </p>
          <p className="mt-1 text-sm text-slate-100">
            {meta.based_on_previous_results ? "Yes" : "No"}
          </p>
        </div>

        <div className="rounded-2xl border border-slate-800 bg-slate-950/50 p-3">
          <p className="text-[11px] font-semibold uppercase tracking-[0.14em] text-slate-400">
            Fallback used
          </p>
          <p className="mt-1 text-sm text-slate-100">{meta.fallback_used ? "Yes" : "No"}</p>
        </div>
      </div>

      {hasFallbackReason ? (
        <div className="mt-3 rounded-2xl border border-amber-500/20 bg-amber-500/10 p-3">
          <p className="text-[11px] font-semibold uppercase tracking-[0.14em] text-amber-300">
            Fallback note
          </p>
          <p className="mt-1 text-sm text-amber-100">{meta.fallback_reason}</p>
        </div>
      ) : null}
    </div>
  );
}

export function MessageBubble({ message }: MessageBubbleProps) {
  const responseLabel = getResponseLabel(message.responseType);
  const shouldShowMeta = message.role === "assistant" && shouldRenderMeta(message.meta);

  return (
    <div
      className={`max-w-3xl rounded-2xl border px-4 py-3 ${
        message.role === "user"
          ? "ml-auto border-cyan-500/30 bg-cyan-500/10"
          : "border-slate-800 bg-slate-950/60"
      }`}
    >
      <div className="mb-2 flex items-center justify-between gap-4">
        <p className="text-xs font-semibold uppercase tracking-[0.18em] text-slate-400">
          {message.role === "user" ? "You" : "Assistant"}
        </p>

        {responseLabel ? (
          <span className="rounded-full border border-slate-700 px-2 py-1 text-[10px] font-medium uppercase tracking-wide text-slate-400">
            {responseLabel}
          </span>
        ) : null}
      </div>

      <p className="text-sm leading-6 text-slate-100">{message.text}</p>

      {shouldShowMeta && message.meta ? <MetaSection meta={message.meta} /> : null}

      {message.products?.length ? (
        <p className="mb-2 mt-3 text-xs text-slate-400">
          Showing {message.products.length} results
        </p>
      ) : null}

      {message.uploadedImagePreviewUrl ? (
        <div className="mt-4">
          <img
            src={message.uploadedImagePreviewUrl}
            alt="Uploaded preview"
            className="h-40 w-40 rounded-2xl border border-slate-800 object-cover"
          />
        </div>
      ) : null}

      {message.products && message.products.length > 0 ? (
        <div className="mt-4 grid gap-3 sm:grid-cols-2 xl:grid-cols-3">
          {message.products.map((product) => (
            <ProductCard key={product.id} product={product} />
          ))}
        </div>
      ) : null}
    </div>
  );
}