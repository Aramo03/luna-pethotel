import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { api, formatAmd } from "../api.js";

export default function ProductDetails({ t }) {
  const { id } = useParams();
  const [product, setProduct] = useState(null);
  const [state, setState] = useState("loading");
  const [image, setImage] = useState("");

  useEffect(() => {
    let active = true;
    setState("loading");
    api.product(id).then((data) => { if (active) { setProduct(data); setImage(data.image || ""); setState("ready"); } }).catch(() => { if (active) setState("error"); });
    return () => { active = false; };
  }, [id]);

  if (state === "loading") return <div className="shop-state" role="status">{t.shopLoading}</div>;
  if (state === "error" || !product) return <div className="shop-state shop-error" role="alert">{t.shopLoadError}<p><Link to="/shop" className="shop-back">{t.backToShop}</Link></p></div>;

  const animal = product.suitable_for === "dog" ? t.dogs : product.suitable_for === "cat" ? t.cats : t.both;
  const categoryName = t.shopCategories?.[product.category?.slug] || product.category?.name;
  const stockLabel = product.in_stock ? `${t.inStock} · ${product.stock_quantity} ${t.stockLeft}` : t.outOfStock;
  const images = [product.image, ...(product.additional_images || []).map((item) => item.image)].filter(Boolean);
  return (
    <div className="product-detail-page">
      <Link to="/shop" className="shop-back">← {t.backToShop}</Link>
      <div className="product-detail-layout">
        <div className="product-detail-gallery">
          <div className="product-detail-main-image">{image ? <img src={image} alt={product.name} /> : <span className="shop-image-placeholder" aria-hidden="true">✦</span>}</div>
          {images.length > 1 && <div className="product-thumbnails">{images.map((src, index) => <button type="button" key={`${src}-${index}`} className={image === src ? "selected" : ""} onClick={() => setImage(src)} aria-label={`${t.productDetails} ${index + 1}`}><img src={src} alt="" /></button>)}</div>}
        </div>
        <article className="product-detail-copy">
          <span className="eyebrow">{categoryName}</span>
          <h1>{product.name}</h1>
          {Number(product.rating) > 0 && <div className="product-detail-rating">★ {product.rating} <span>{t.rating}</span></div>}
          <p className="product-detail-description">{product.description}</p>
          <div className="product-detail-price">{product.discount_price && <del>{formatAmd(product.price)}</del>}<strong>{formatAmd(product.effective_price)}</strong></div>
          <dl className="product-facts"><div><dt>{t.suitableFor}</dt><dd>{animal}</dd></div><div><dt>{t.productDetails}</dt><dd>{stockLabel}</dd></div></dl>
          {product.is_featured && <span className="product-detail-featured">{t.featuredProducts}</span>}
        </article>
      </div>
    </div>
  );
}
