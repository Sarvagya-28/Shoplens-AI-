import { Aperture, Search, ShoppingBag } from 'lucide-react';
import { NavLink } from 'react-router-dom';

const linkClass = ({ isActive }) =>
  [
    'inline-flex items-center gap-2 rounded-md px-3 py-2 text-sm font-medium transition',
    isActive ? 'bg-graphite text-white' : 'text-ink hover:bg-white',
  ].join(' ');

export default function Header() {
  return (
    <header className="sticky top-0 z-20 border-b border-slate-200 bg-mist/95 backdrop-blur">
      <div className="mx-auto flex max-w-7xl items-center justify-between px-4 py-3 sm:px-6 lg:px-8">
        <NavLink to="/" className="flex items-center gap-3" aria-label="ShopLens AI home">
          <span className="grid h-10 w-10 place-items-center rounded-md bg-graphite text-white">
            <Aperture className="h-5 w-5" />
          </span>
          <span>
            <span className="block text-lg font-semibold">ShopLens AI</span>
            <span className="block text-xs text-slate-500">Multimodal retrieval</span>
          </span>
        </NavLink>
        <nav className="flex items-center gap-2">
          <NavLink to="/" className={linkClass}>
            <ShoppingBag className="h-4 w-4" />
            Home
          </NavLink>
          <NavLink to="/search" className={linkClass}>
            <Search className="h-4 w-4" />
            Search
          </NavLink>
        </nav>
      </div>
    </header>
  );
}

