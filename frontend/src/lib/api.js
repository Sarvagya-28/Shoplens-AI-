const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000';

async function request(path, options = {}) {
  const response = await fetch(`${API_BASE}${path}`, options);
  if (!response.ok) {
    const message = await response.text();
    throw new Error(message || `Request failed with ${response.status}`);
  }
  return response.json();
}

export function mediaUrl(path) {
  if (!path) return '';
  if (path.startsWith('http')) return path;
  return `${API_BASE}${path}`;
}

export function getProducts() {
  return request('/products');
}

export function getProduct(id) {
  return request(`/product/${id}`);
}

export function searchText(query, topK) {
  return request('/search/text', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ query, top_k: topK }),
  });
}

export function searchImage(file, topK) {
  const formData = new FormData();
  formData.append('image', file);
  formData.append('top_k', String(topK));
  return request('/search/image', {
    method: 'POST',
    body: formData,
  });
}

export function searchHybrid(query, file, topK, imageWeight) {
  const formData = new FormData();
  formData.append('text', query);
  formData.append('image', file);
  formData.append('top_k', String(topK));
  formData.append('image_weight', String(imageWeight));
  return request('/search/hybrid', {
    method: 'POST',
    body: formData,
  });
}

