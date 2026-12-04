import { useEffect, useState } from 'react';
import ProductCard from '../components/ProductCard.jsx';
import SearchWorkspace from '../components/SearchWorkspace.jsx';
import { getProducts } from '../lib/api.js';

export default function Home() {
  const [products, setProducts] = useState([]);

  useEffect(() => {
    let ignore = false;
    getProducts()
      .then((data) => {
        if (!ignore) setProducts(data.products || []);
      })
      .catch(() => {
        if (!ignore) setProducts([]);
      });
    return () => {
      ignore = true;
    };
  }, []);

  const featured = products.slice(0, 6).map((product, index) => ({
    rank: index + 1,
    score: 0.92 - index * 0.03,
    product,
  }));

  return (
    <>
      <SearchWorkspace />
      {featured.length > 0 && (
        <section className="mx-auto max-w-7xl px-4 py-8 sm:px-6 lg:px-8">
          <div className="mb-4 flex items-end justify-between gap-4">
            <div>
              <h2 className="text-xl font-semibold text-graphite">Indexed Products</h2>
              <p className="mt-1 text-sm text-slate-600">{products.length} products ready for retrieval</p>
            </div>
          </div>
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
            {featured.map((result) => (
              <ProductCard key={result.product.id} result={result} />
            ))}
          </div>
        </section>
      )}
    </>
  );
}

