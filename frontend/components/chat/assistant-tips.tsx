type AssistantTipsProps = {
  onTipClick: (value: string) => void;
};

const tips = [
  {
    title: "Text recommendation",
    description: "Ask for catalog-grounded suggestions using category, budget, or use case.",
    example: "Show me running shoes under $100",
  },
  {
    title: "Refinement",
    description: "Narrow the latest shortlist with color, price, or preference changes.",
    example: "Only black ones",
  },
  {
    title: "Image search",
    description: "Upload a product image to find visually similar items from the catalog.",
    example: "Find something like this image",
  },
];

export function AssistantTips({ onTipClick }: AssistantTipsProps) {
  return (
    <div className="rounded-3xl border border-slate-800 bg-slate-950/40 p-4">
      <div className="mb-4">
        <h3 className="text-sm font-semibold uppercase tracking-[0.18em] text-slate-300">
          Assistant tips
        </h3>
        <p className="mt-2 text-sm leading-6 text-slate-400">
          This assistant is designed for grounded commerce discovery. It recommends only products
          that exist in the local catalog and explains the retrieval path clearly.
        </p>
      </div>

      <div className="grid gap-3">
        {tips.map((tip) => (
          <button
            key={tip.title}
            type="button"
            onClick={() => onTipClick(tip.example)}
            className="rounded-2xl border border-slate-800 bg-slate-900/70 p-4 text-left transition hover:border-cyan-400 hover:bg-slate-900"
          >
            <div className="flex items-start justify-between gap-3">
              <div>
                <p className="text-sm font-semibold text-white">{tip.title}</p>
                <p className="mt-1 text-sm leading-6 text-slate-400">{tip.description}</p>
              </div>

              <span className="shrink-0 rounded-full border border-slate-700 bg-slate-950 px-2.5 py-1 text-[10px] font-medium uppercase tracking-[0.14em] text-slate-300">
                Try
              </span>
            </div>

            <p className="mt-3 text-sm font-medium text-cyan-400">{tip.example}</p>
          </button>
        ))}
      </div>
    </div>
  );
}