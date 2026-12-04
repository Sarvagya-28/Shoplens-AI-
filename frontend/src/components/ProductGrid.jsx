import ProductCard from './ProductCard.jsx';

export default function ProductGrid({ results }) {
  return (
    <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-3">
      {results.map((result) => (
        <ProductCard key={result.product.id} result={result} />
      ))}
    </div>
  );
}

