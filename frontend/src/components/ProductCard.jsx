import { ArrowUpRight, BadgeDollarSign } from 'lucide-react';
import { Link } from 'react-router-dom';
import { mediaUrl } from '../lib/api.js';

export default function ProductCard({ result }) {
  const { product, score, rank } = result;
  const scorePercent = Math.max(0, Math.min(100, Math.round(score * 100)));
  const color = scorePercent > 80 ? '#0f8b8d' : scorePercent > 55 ? '#d79b2d' : '#d85b4a';

  return (
    <article className="overflow-hidden rounded-md border border-slate-200 bg-white shadow-sm transition hover:-translate-y-0.5 hover:shadow-panel">
      <Link to={`/product/${product.id}`} className="block">
        <div className="aspect-square bg-slate-100">
          <img src={mediaUrl(product.image_url)} alt={product.title} className="h-full w-full object-cover" />
        </div>
        <div className="p-4">
          <div className="flex items-start justify-between gap-3">
            <div className="min-w-0">
              <p className="text-xs font-semibold uppercase text-slate-500">#{rank} · {product.category}</p>
              <h2 className="mt-1 line-clamp-2 text-base font-semibold text-graphite">{product.title}</h2>
            </div>
            <div
              className="score-ring grid h-12 w-12 shrink-0 place-items-center rounded-full text-xs font-bold text-graphite"
              style={{ '--score': scorePercent, '--score-color': color }}
              title={`Similarity ${scorePercent}%`}
            >
              {scorePercent}
            </div>
          </div>
          <div className="mt-4 flex items-center justify-between gap-3">
            <span className="inline-flex items-center gap-1 text-sm font-semibold text-ink">
              <BadgeDollarSign className="h-4 w-4 text-teal" />
              {product.price ? `$${product.price.toFixed(0)}` : 'N/A'}
            </span>
            <span className="inline-flex items-center gap-1 text-sm font-semibold text-coral">
              View
              <ArrowUpRight className="h-4 w-4" />
            </span>
          </div>
        </div>
      </Link>
    </article>
  );
}

