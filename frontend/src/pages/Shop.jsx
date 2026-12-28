import { useEffect, useMemo, useState } from "react";
import { Link } from "react-router-dom";
import { api, formatAmd } from "../api.js";

function ProductCard({ product, t }) {
  const suitable = product.suitable_for === "dog" ? t.dogs : product.suitable_for === "cat" ? t.cats : t.both;
  const categoryName = t.shopCategories?.[product.category?.slug] || product.category?.name;
  return (
    <article className="shop-card">
      <Link className="shop-card-image" to={`/shop/${product.id}`} aria-label={`${t.viewDetails}: ${product.name}`}>
        {product.image ? <img src={product.image} alt={product.name} loading="lazy" /> : <span className="shop-image-placeholder" aria-hidden="true">✦</span>}
        {product.is_featured && <span className="shop-badge">{t.featuredProducts}</span>}
      </Link>
      <div className="shop-card-copy">
        <div className="shop-card-meta"><span>{categoryName}</span><span>{suitable}</span></div>
        <h3><Link to={`/shop/${product.id}`}>{product.name}</Link></h3>
        <p>{product.short_description}</p>
        <div className="shop-card-bottom">
          <div className="shop-price">
            {product.discount_price && <del>{formatAmd(product.price)}</del>}
            <strong>{formatAmd(product.effective_price)}</strong>
          </div>
          {Number(product.rating) > 0 && <span className="shop-rating" aria-label={`${t.rating}: ${product.rating} / 5`}>★ {product.rating}</span>}
        </div>
      </div>
    </article>
  );
}

export default function Shop({ t }) {
  const [categories, setCategories] = useState([]);
  const [products, setProducts] = useState([]);
  const [search, setSearch] = useState("");
  const [category, setCategory] = useState("");
  const [ordering, setOrdering] = useState("");
  const [retryKey, setRetryKey] = useState(0);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(false);
  const [next, setNext] = useState(null);
  const [loadingMore, setLoadingMore] = useState(false);
  const [moreError, setMoreError] = useState(false);

  useEffect(() => {
    api.categories().then((data) => setCategories(data.results || data)).catch(() => setCategories([]));
  }, []);

  useEffect(() => {
    let active = true;
    setLoading(true);
    setError(false);
    const timer = window.setTimeout(() => {
      api.products({ search, category, ordering, page_size: 24 }).then((data) => {
        if (!active) return;
        setProducts(data.results || data);
        setNext(data.next || null);
      }).catch(() => { if (active) setError(true); }).finally(() => { if (active) setLoading(false); });
    }, search ? 220 : 0);
    return () => { active = false; window.clearTimeout(timer); };
  }, [search, category, ordering, retryKey]);

  const featured = useMemo(() => products.filter((item) => item.is_featured).slice(0, 3), [products]);
  const arrivals = useMemo(() => [...products].sort((a, b) => new Date(b.created_at) - new Date(a.created_at)).slice(0, 3), [products]);

  return (
    <div className="shop-page">
      <section className="shop-hero">
        <div className="shop-hero-copy">
          <span className="eyebrow">{t.shopEyebrow}</span>
          <h1>{t.shopTitle}</h1>
          <p>{t.shopLead}</p>
        </div>
        <div className="shop-hero-art" aria-hidden="true"><span>✦</span><span>✧</span><span>♡</span></div>
      </section>

      <section className="shop-content">
        <div className="shop-toolbar">
          <label className="shop-search"><span aria-hidden="true">⌕</span><input type="search" value={search} onChange={(event) => setSearch(event.target.value)} placeholder={t.searchProducts} aria-label={t.searchProducts} /></label>
          <label className="shop-select-label"><span>{t.allCategories}</span><select value={category} onChange={(event) => setCategory(event.target.value)} aria-label={t.allCategories}><option value="">{t.allCategories}</option>{categories.map((item) => <option key={item.id} value={item.slug}>{t.shopCategories?.[item.slug] || item.name}</option>)}</select></label>
          <label className="shop-select-label"><span>{t.sortBy}</span><select value={ordering} onChange={(event) => setOrdering(event.target.value)} aria-label={t.sortBy}><option value="">{t.sortFeatured}</option><option value="-created_at">{t.sortNewest}</option><option value="price">{t.sortPriceLow}</option><option value="-price">{t.sortPriceHigh}</option><option value="-rating">{t.sortRating}</option></select></label>
        </div>

        {loading ? <div className="shop-state" role="status">{t.shopLoading}</div> : error ? <div className="shop-state shop-error" role="alert">{t.shopLoadError} <button type="button" onClick={() => setRetryKey((value) => value + 1)}>{t.browseShop}</button></div> : products.length === 0 ? <div className="shop-state">{t.noProducts}</div> : <>
          {!search && !category && featured.length > 0 && <section className="shop-shelf"><div className="shop-shelf-head"><span className="eyebrow">{t.shopEyebrow}</span><h2>{t.featuredProducts}</h2></div><div className="shop-grid">{featured.map((item) => <ProductCard key={`featured-${item.id}`} product={item} t={t} />)}</div></section>}
          {!search && !category && arrivals.length > 0 && <section className="shop-shelf shop-arrivals"><div className="shop-shelf-head"><span className="eyebrow">✦</span><h2>{t.newArrivals}</h2></div><div className="shop-grid">{arrivals.map((item) => <ProductCard key={`arrival-${item.id}`} product={item} t={t} />)}</div></section>}
          <section className="shop-shelf"><div className="shop-shelf-head"><span className="eyebrow">{t.shop}</span><h2>{t.allProducts}</h2></div><div className="shop-grid">{products.map((item) => <ProductCard key={item.id} product={item} t={t} />)}</div></section>
          {next && <div className="shop-more"><button type="button" disabled={loadingMore} onClick={async () => { setLoadingMore(true); setMoreError(false); try { const data = await api.productsPage(next); setProducts((items) => [...items, ...(data.results || [])]); setNext(data.next || null); } catch { setMoreError(true); } finally { setLoadingMore(false); } }}>{loadingMore ? t.shopLoading : t.loadMore}</button></div>}
          {moreError && <p className="shop-more-error" role="alert">{t.loadFailed}</p>}
        </>}
      </section>
    </div>
  );
}
