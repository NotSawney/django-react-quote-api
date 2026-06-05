import QuoteForm from "./QuoteForm.jsx";

export default function App() {
  return (
    <div className="page">
      <header className="site-header">
        <div className="brand">
          <span className="brand-mark">◣◢</span> Lingua
          <span className="brand-sub">Translation &amp; Localization</span>
        </div>
        <nav className="site-nav">
          <a href="#services">Services</a>
          <a href="#about">About</a>
          <a className="active" href="#quote">Get a quote</a>
        </nav>
      </header>

      <main>
        <section className="hero">
          <p className="eyebrow">Certified · 60+ languages · 24h turnaround</p>
          <h1>Professional translation your business can trust.</h1>
          <p className="lede">
            Tell us about your project and attach your document — we&apos;ll send a
            transparent, fixed quote within one business day.
          </p>
        </section>

        <section id="quote" className="quote-section">
          <QuoteForm />
        </section>
      </main>

      <footer className="site-footer">
        <span>© {new Date().getFullYear()} Lingua Translation Services</span>
        <span className="footer-note">
          Demo build — Django REST + React · David Segovia
        </span>
      </footer>
    </div>
  );
}
