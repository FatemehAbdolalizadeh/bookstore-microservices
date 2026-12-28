
import { useState, useEffect } from 'react'
import './App.css'

function App() {
  const [products, setProducts] = useState([])
  useEffect(() => {
  fetch('http://localhost:8000/products')
    .then((response) => response.json())
   .then((data) => {
     console.log('محصولات دریافتی:', data)
    setProducts(data)
      })
    .catch((error) => console.error('خطا در دریافت محصولات:', error))
}, [])

  const [cart, setCart] = useState([])
  const [showCart, setShowCart] = useState(false)
  const [searchTerm, setSearchTerm] = useState('')

  const addToCart = (product) => {
    setCart((currentCart) => {
      const existing = currentCart.find((item) => item.id === product.id)

      if (existing) {
        if (existing.quantity >= product.stock) {
        alert('تعداد درخواستی بیشتر از موجودی انبار است!')
        return currentCart
        }
        return currentCart.map((item) =>
          item.id === product.id
            ? { ...item, quantity: item.quantity + 1 }
            : item
        )
      }

      return [...currentCart, { ...product, quantity: 1 }]
    })
  }

  const removeFromCart = (id) => {
    setCart((currentCart) => currentCart.filter((item) => item.id !== id))
  }

  const totalItems = cart.reduce((sum, item) => sum + item.quantity, 0)
  const totalPrice = cart.reduce(
    (sum, item) => sum + item.price * item.quantity,
    0
  )
  const filteredProducts = products.filter((product) =>
  product.name.includes(searchTerm.trim())
  )

  return (
    <div dir="rtl">
      <header className="header">
        <h2>فروشگاه من 🛍️</h2>
        <input
        placeholder="جست‌وجوی محصولات..."
        value={searchTerm}
        onChange={(e) => setSearchTerm(e.target.value)}
        />
        <button className="cart" onClick={() => setShowCart(!showCart)}>
          🛒 سبد خرید ({totalItems})
        </button>
      </header>

      {showCart && (
        <section className="cart-panel">
          <h2>سبد خرید شما</h2>

          {cart.length === 0 ? (
            <p>سبد خرید خالی است.</p>
          ) : (
            <>
              {cart.map((item) => (
                <div className="cart-item" key={item.id}>
                  <span>{item.emoji} {item.name}</span>
                  <div className="quantity-controls">
                  <button onClick={() => addToCart(item)}>+</button>
                  <span>تعداد: {item.quantity}</span>
                  <button
                  onClick={() =>
                  setCart((currentCart) =>
                   currentCart.map((cartItem) =>
                   cartItem.id === item.id
                  ? { ...cartItem, quantity: cartItem.quantity - 1 }
                   : cartItem
                  )
      )
    }
    disabled={item.quantity <= 1}
  >
    −
  </button>
</div>
                  <button onClick={() => removeFromCart(item.id)}>
                    حذف
                  </button>
                </div>
              ))}
              <h3>مجموع: {totalPrice.toLocaleString('fa-IR')} تومان</h3>
            </>
          )}
        </section>
      )}

      <nav className="nav">
        <a href="#">صفحه اصلی</a>
        <a href="#products">محصولات</a>
        <a href="#">درباره ما</a>
        <a href="#">تماس با ما</a>
      </nav>

      <main>
        <section className="hero">
          <div>
            <h1>به فروشگاه ما خوش آمدید</h1>
            <p>خرید آسان، سریع و مطمئن</p>
            <button onClick={() => document.getElementById('products').scrollIntoView()}>
              مشاهده محصولات
            </button>
          </div>
          <span>🛍️</span>
        </section>

        <section className="products" id="products">
          <h2>محصولات پرفروش</h2>
          <div className="product-grid">
            {filteredProducts.map((product) => (
              <div className="product-card" key={product.id}>
                <div className="product-image">
                {product.name.toLowerCase().includes('laptop') ? '💻' : '📦'}</div>
                <h3>{product.name}</h3>
                <p>{product.price.toLocaleString('fa-IR')} تومان</p>
                <p>موجودی: {product.stock} عدد</p>
                <button
                  onClick={() => addToCart(product)}
                  disabled={product.stock <= 0}
                >
                  {product.stock <= 0 ? 'ناموجود' : 'افزودن به سبد خرید'}
                </button>
                
              </div>
            ))}
          </div>
        </section>
      </main>

      <footer>
        فروشگاه من | تمامی حقوق محفوظ است © ۱۴۰۵
      </footer>
    </div>
  )
}

export default App
