import { ImagePlus, Loader2, Search, SlidersHorizontal, Sparkles, Type } from 'lucide-react';
import { useMemo, useState } from 'react';
import { searchHybrid, searchImage, searchText } from '../lib/api.js';
import ProductGrid from './ProductGrid.jsx';
import ResultStats from './ResultStats.jsx';

const modes = [
  { id: 'text', label: 'Text', icon: Type },
  { id: 'image', label: 'Image', icon: ImagePlus },
  { id: 'hybrid', label: 'Hybrid', icon: Sparkles },
];

export default function SearchWorkspace({ initialQuery = 'white running shoes' }) {
  const [mode, setMode] = useState('text');
  const [query, setQuery] = useState(initialQuery);
  const [topK, setTopK] = useState(8);
  const [imageWeight, setImageWeight] = useState(0.55);
  const [file, setFile] = useState(null);
  const [preview, setPreview] = useState('');
  const [response, setResponse] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const canSearch = useMemo(() => {
    if (mode === 'text') return query.trim().length > 0;
    if (mode === 'image') return Boolean(file);
    return query.trim().length > 0 && Boolean(file);
  }, [file, mode, query]);

  function handleFileChange(event) {
    const nextFile = event.target.files?.[0];
    setFile(nextFile || null);
    setPreview(nextFile ? URL.createObjectURL(nextFile) : '');
  }

  async function runSearch(event) {
    event.preventDefault();
    if (!canSearch) return;
    setLoading(true);
    setError('');
    try {
      const result =
        mode === 'text'
          ? await searchText(query, topK)
          : mode === 'image'
            ? await searchImage(file, topK)
            : await searchHybrid(query, file, topK, imageWeight);
      setResponse(result);
    } catch (err) {
      setError(err.message || 'Search failed');
    } finally {
      setLoading(false);
    }
  }

  return (
    <section className="border-b border-slate-200 bg-white">
      <div className="mx-auto grid max-w-7xl gap-6 px-4 py-6 sm:px-6 lg:grid-cols-[380px_1fr] lg:px-8">
        <form onSubmit={runSearch} className="rounded-md border border-slate-200 bg-white p-4 shadow-panel">
          <div className="mb-4 grid grid-cols-3 gap-2 rounded-md bg-slate-100 p-1">
            {modes.map(({ id, label, icon: Icon }) => (
              <button
                key={id}
                type="button"
                title={`${label} search`}
                onClick={() => setMode(id)}
                className={[
                  'flex h-10 items-center justify-center gap-2 rounded-md text-sm font-semibold transition',
                  mode === id ? 'bg-graphite text-white shadow-sm' : 'text-slate-600 hover:bg-white',
                ].join(' ')}
              >
                <Icon className="h-4 w-4" />
                <span>{label}</span>
              </button>
            ))}
          </div>

          {(mode === 'text' || mode === 'hybrid') && (
            <label className="block">
              <span className="mb-2 block text-sm font-semibold text-ink">Query</span>
              <textarea
                value={query}
                onChange={(event) => setQuery(event.target.value)}
                rows={4}
                className="min-h-28 w-full resize-none rounded-md border border-slate-300 bg-white px-3 py-3 text-sm outline-none transition focus:border-teal focus:ring-2 focus:ring-teal/15"
                placeholder="white running shoes"
              />
            </label>
          )}

          {(mode === 'image' || mode === 'hybrid') && (
            <label className="mt-4 block">
              <span className="mb-2 block text-sm font-semibold text-ink">Image</span>
              <div className="grid min-h-44 place-items-center rounded-md border border-dashed border-slate-300 bg-slate-50 p-4 text-center">
                {preview ? (
                  <img src={preview} alt="Selected product" className="max-h-48 rounded-md object-contain" />
                ) : (
                  <div className="grid place-items-center gap-2 text-slate-500">
                    <ImagePlus className="h-8 w-8 text-coral" />
                    <span className="text-sm font-medium">Upload product image</span>
                  </div>
                )}
              </div>
              <input
                type="file"
                accept="image/*"
                onChange={handleFileChange}
                className="mt-3 block w-full text-sm text-slate-600 file:mr-3 file:rounded-md file:border-0 file:bg-graphite file:px-3 file:py-2 file:text-sm file:font-semibold file:text-white hover:file:bg-ink"
              />
            </label>
          )}

          <div className="mt-4 grid gap-4">
            <label className="block">
              <span className="mb-2 flex items-center gap-2 text-sm font-semibold text-ink">
                <SlidersHorizontal className="h-4 w-4" />
                Top K
              </span>
              <input
                type="number"
                min="1"
                max="50"
                value={topK}
                onChange={(event) => setTopK(Number(event.target.value))}
                className="h-11 w-full rounded-md border border-slate-300 px-3 text-sm outline-none focus:border-teal focus:ring-2 focus:ring-teal/15"
              />
            </label>

            {mode === 'hybrid' && (
              <label className="block">
                <span className="mb-2 block text-sm font-semibold text-ink">
                  Image Weight {Math.round(imageWeight * 100)}%
                </span>
                <input
                  type="range"
                  min="0"
                  max="1"
                  step="0.05"
                  value={imageWeight}
                  onChange={(event) => setImageWeight(Number(event.target.value))}
                  className="w-full accent-teal"
                />
              </label>
            )}
          </div>

          <button
            type="submit"
            disabled={!canSearch || loading}
            className="mt-5 flex h-12 w-full items-center justify-center gap-2 rounded-md bg-teal px-4 font-semibold text-white transition hover:bg-teal/90 disabled:cursor-not-allowed disabled:bg-slate-300"
          >
            {loading ? <Loader2 className="h-5 w-5 animate-spin" /> : <Search className="h-5 w-5" />}
            Search
          </button>

          {error && <p className="mt-3 rounded-md bg-coral/10 px-3 py-2 text-sm font-medium text-coral">{error}</p>}
        </form>

        <div className="min-h-[520px]">
          {response ? (
            <>
              <ResultStats response={response} />
              <ProductGrid results={response.results} />
            </>
          ) : (
            <div className="grid h-full min-h-[420px] place-items-center rounded-md border border-slate-200 bg-mist p-8 text-center">
              <div>
                <div className="mx-auto mb-4 grid h-14 w-14 place-items-center rounded-md bg-amber text-white">
                  <Search className="h-7 w-7" />
                </div>
                <h1 className="text-3xl font-semibold tracking-normal text-graphite">ShopLens AI</h1>
                <p className="mt-2 max-w-md text-sm leading-6 text-slate-600">
                  Search products with text, an image, or both.
                </p>
              </div>
            </div>
          )}
        </div>
      </div>
    </section>
  );
}

