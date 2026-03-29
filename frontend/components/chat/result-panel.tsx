import { ChatResponseMeta, ProductCardItem } from "../../lib/api";
import { ProductCard } from "./product-card";

type ResultPanelProps = {
  products: ProductCardItem[];
  meta?: ChatResponseMeta | null;
};

function prettyValue(value?: string | null): string {
  if (!value) {
    return "Not set";
  }

  return value.replaceAll("_", " ").replace(/\b\w/g, (char) => char.toUpperCase());
}

export function ResultPanel({ products, meta }: ResultPanelProps) {
  return (
    <aside className="lg:sticky lg:top-6 lg:h-[calc(100vh-3rem)]">
      <div className="flex h-full min-h-[600px] flex-col rounded-3xl border border-slate-800 bg-slate-900/80 p-5 shadow-2xl shadow-black/20">
        <div className="mb-4 shrink-0">
          <h2 className="text-lg font-semibold text-white">Current result panel</h2>
          <p className="mt-1 text-sm text-slate-400">
            This panel keeps the latest grounded result set and decision context visible while the
            conversation continues.
          </p>
        </div>

        {products.length === 0 ? (
          <div className="rounded-2xl border border-dashed border-slate-700 bg-slate-950/40 p-6">
            <p className="text-sm font-semibold text-white">No active result set yet</p>
            <p className="mt-2 text-sm leading-6 text-slate-400">
              Ask for a recommendation or upload an image to populate this panel with grounded catalog
              products.
            </p>

            <div className="mt-4 grid gap-3">
              <div className="rounded-2xl border border-slate-800 bg-slate-900/70 p-3">
                <p className="text-xs font-semibold uppercase tracking-[0.16em] text-slate-400">
                  Example recommendation
                </p>
                <p className="mt-2 text-sm text-slate-200">Show me running shoes under $100</p>
              </div>

              <div className="rounded-2xl border border-slate-800 bg-slate-900/70 p-3">
                <p className="text-xs font-semibold uppercase tracking-[0.16em] text-slate-400">
                  Example image search
                </p>
                <p className="mt-2 text-sm text-slate-200">Upload a product image and press Send</p>
              </div>
            </div>
          </div>
        ) : (
          <>
            {meta ? (
              <div className="mb-4 shrink-0 rounded-2xl border border-cyan-500/20 bg-cyan-500/5 p-4">
                <p className="text-xs font-semibold uppercase tracking-[0.18em] text-cyan-300">
                  Current retrieval summary
                </p>

                <div className="mt-3 grid gap-3 sm:grid-cols-2">
                  <div className="rounded-2xl border border-slate-800 bg-slate-950/50 p-3">
                    <p className="text-[11px] font-semibold uppercase tracking-[0.14em] text-slate-400">
                      Mode
                    </p>
                    <p className="mt-1 text-sm text-slate-100">{prettyValue(meta.mode)}</p>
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
                  {meta.applied_filters.length > 0 ? (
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
              </div>
            ) : null}

            <div className="min-h-0 flex-1 overflow-y-auto pr-1">
              <div className="space-y-4">
                {products.map((product) => (
                  <ProductCard key={product.id} product={product} compact />
                ))}
              </div>
            </div>
          </>
        )}
      </div>
    </aside>
  );
}