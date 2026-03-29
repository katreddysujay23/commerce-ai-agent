import Image from "next/image";
import { useState } from "react";

import { ProductCardItem, resolveProductImageUrl } from "../../lib/api";

function formatPrice(price: number, currency: string): string {
  return new Intl.NumberFormat("en-US", {
    style: "currency",
    currency,
  }).format(price);
}

function formatCategory(category: string): string {
  return category
    .split("_")
    .map((part) => part[0].toUpperCase() + part.slice(1))
    .join(" ");
}

type ProductCardProps = {
  product: ProductCardItem;
  compact?: boolean;
};

export function ProductCard({ product, compact = false }: ProductCardProps) {
  const [imageError, setImageError] = useState(false);
  const resolvedImageUrl = resolveProductImageUrl(product);
  const showImage = !imageError;

  if (compact) {
    return (
      <article className="flex gap-4 rounded-2xl border border-slate-800 bg-slate-950/50 p-3 transition hover:border-slate-700">
        <div className="relative h-20 w-20 shrink-0 overflow-hidden rounded-xl border border-slate-800 bg-slate-900">
          {showImage ? (
            <Image
              src={resolvedImageUrl}
              alt={product.title}
              fill
              className="object-cover"
              unoptimized
              onError={() => setImageError(true)}
            />
          ) : (
            <div className="flex h-full w-full items-center justify-center px-2 text-center text-[10px] font-medium uppercase tracking-[0.12em] text-slate-500">
              No Image
            </div>
          )}
        </div>

        <div className="min-w-0 flex-1">
          <p className="text-xs font-medium uppercase tracking-wide text-cyan-400">
            {product.brand}
          </p>
          <h3 className="truncate text-sm font-semibold text-white">{product.title}</h3>
          <p className="mt-1 text-xs text-slate-400">{formatCategory(product.category)}</p>

          <div className="mt-2 flex flex-wrap items-center gap-2">
            {product.color ? (
              <span className="rounded-full border border-slate-700 bg-slate-900 px-2 py-1 text-[10px] uppercase tracking-[0.12em] text-slate-300">
                {product.color}
              </span>
            ) : null}
          </div>

          <div className="mt-2 flex items-center justify-between text-sm">
            <span className="font-semibold text-white">
              {formatPrice(product.price, product.currency)}
            </span>
            <span className="text-slate-300">★ {product.rating.toFixed(1)}</span>
          </div>
        </div>
      </article>
    );
  }

  return (
    <article className="overflow-hidden rounded-2xl border border-slate-800 bg-slate-900 transition hover:border-slate-700 hover:shadow-lg hover:shadow-black/20">
      <div className="relative h-36 w-full border-b border-slate-800 bg-slate-900">
        {showImage ? (
          <Image
            src={resolvedImageUrl}
            alt={product.title}
            fill
            className="object-cover"
            unoptimized
            onError={() => setImageError(true)}
          />
        ) : (
          <div className="flex h-full w-full items-center justify-center px-4 text-center text-xs font-medium uppercase tracking-[0.14em] text-slate-500">
            Image unavailable
          </div>
        )}
      </div>

      <div className="space-y-2 p-3">
        <p className="text-xs font-medium uppercase tracking-wide text-cyan-400">
          {product.brand}
        </p>
        <h3 className="text-sm font-semibold leading-6 text-white">{product.title}</h3>
        <p className="text-xs text-slate-400">{formatCategory(product.category)}</p>

        <div className="flex flex-wrap items-center gap-2">
          {product.color ? (
            <span className="rounded-full border border-slate-700 bg-slate-950 px-2 py-1 text-[10px] uppercase tracking-[0.12em] text-slate-300">
              {product.color}
            </span>
          ) : null}
        </div>

        <div className="flex items-center justify-between text-sm">
          <span className="font-semibold text-white">
            {formatPrice(product.price, product.currency)}
          </span>
          <span className="text-slate-300">★ {product.rating.toFixed(1)}</span>
        </div>
      </div>
    </article>
  );
}