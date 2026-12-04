import { ArrowLeft, BadgeDollarSign, Tag } from 'lucide-react';
import { useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import { getProduct, mediaUrl } from '../lib/api.js';

export default function ProductDetails() {
  const { id } = useParams();
  const [product, setProduct] = useState(null);
  const [error, setError] = useState('');

  useEffect(() => {
    let ignore = false;
    getProduct(id)
      .then((data) => {
        if (!ignore) setProduct(data);
      })
      .catch((err) => {
        if (!ignore) setError(err.message || 'Product not found');
      });
    return () => {
      ignore = true;
    };
  }, [id]);

  if (error) {
    return (
      <section className="mx-auto max-w-4xl px-4 py-10 sm:px-6 lg:px-8">
        <Link to="/search" className="mb-5 inline-flex items-center gap-2 text-sm font-semibold text-teal">
          <ArrowLeft className="h-4 w-4" />
          Search
        </Link>
        <div className="rounded-md border border-coral/30 bg-coral/10 p-4 text-coral">{error}</div>
      </section>
    );
  }

  if (!product) {
    return (
      <section className="mx-auto max-w-4xl px-4 py-10 sm:px-6 lg:px-8">
        <div className="h-96 animate-pulse rounded-md bg-white" />
      </section>
    );
  }

  return (
    <section className="mx-auto max-w-6xl px-4 py-8 sm:px-6 lg:px-8">
      <Link to="/search" className="mb-5 inline-flex items-center gap-2 text-sm font-semibold text-teal">
        <ArrowLeft className="h-4 w-4" />
        Search
      </Link>

      <div className="grid overflow-hidden rounded-md border border-slate-200 bg-white shadow-panel lg:grid-cols-[1fr_420px]">
        <div className="bg-slate-100">
          <img src={mediaUrl(product.image_url)} alt={product.title} className="h-full min-h-[420px] w-full object-cover" />
        </div>
        <div className="p-6">
          <p className="text-sm font-semibold uppercase text-slate-500">{product.category}</p>
          <h1 className="mt-2 text-3xl font-semibold tracking-normal text-graphite">{product.title}</h1>
          <p className="mt-2 text-base text-slate-600">{product.brand}</p>

          <div className="mt-6 flex items-center gap-3">
            <span className="inline-flex items-center gap-2 rounded-md bg-teal/10 px-3 py-2 text-sm font-semibold text-teal">
              <BadgeDollarSign className="h-4 w-4" />
              {product.price ? `$${product.price.toFixed(0)}` : 'N/A'}
            </span>
            <span className="inline-flex items-center gap-2 rounded-md bg-amber/10 px-3 py-2 text-sm font-semibold text-amber">
              <Tag className="h-4 w-4" />
              {product.id}
            </span>
          </div>

          {product.description && <p className="mt-6 leading-7 text-slate-700">{product.description}</p>}

          <div className="mt-6 flex flex-wrap gap-2">
            {product.tags.map((tag) => (
              <span key={tag} className="rounded-md border border-slate-200 px-3 py-1 text-sm font-medium text-slate-600">
                {tag}
              </span>
            ))}
          </div>
        </div>
      </div>
    </section>
  );
}

