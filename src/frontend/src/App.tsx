import "./App.css";

export function App() {
  return (
    <div className="app-shell">
      <header className="site-header">
        <a className="brand" href="#overview" aria-label="CampaignIQ home">
          <span className="brand-mark" aria-hidden="true">
            C
          </span>
          <span>CampaignIQ</span>
        </a>

        <nav className="site-nav" aria-label="Main navigation">
          <a href="#overview">Overview</a>
          <a href="#how-it-works">How it works</a>
          <a href="#about">About</a>
        </nav>
      </header>

      <main>
        <section className="hero page-section" id="overview">
          <p className="eyebrow">Campaign response insights</p>
          <h1>Make every campaign decision more informed.</h1>
          <p className="hero-copy">
            CampaignIQ is a decision-support experience for exploring likely
            responses to bank term-deposit campaigns.
          </p>
          <a className="primary-link" href="#how-it-works">
            Explore the approach <span aria-hidden="true">→</span>
          </a>
          <p className="hero-note">
            The prediction workspace is being prepared. No customer information
            is collected on this page.
          </p>
        </section>

        <section className="information-grid page-section" id="how-it-works">
          <div className="section-heading">
            <p className="eyebrow">A clear, focused workflow</p>
            <h2>How CampaignIQ works</h2>
          </div>
          <article className="information-card">
            <span className="card-number" aria-hidden="true">
              01
            </span>
            <h3>Campaign context</h3>
            <p>
              The application is designed around campaign attributes supported
              by its documented data and model contract.
            </p>
          </article>
          <article className="information-card">
            <span className="card-number" aria-hidden="true">
              02
            </span>
            <h3>Model estimate</h3>
            <p>
              A trained classification model will provide an estimate through
              the CampaignIQ API.
            </p>
          </article>
          <article className="information-card">
            <span className="card-number" aria-hidden="true">
              03
            </span>
            <h3>Responsible review</h3>
            <p>
              Any estimate should be considered alongside context, policy, and
              human judgment.
            </p>
          </article>
        </section>

        <section className="about-section page-section" id="about">
          <div>
            <p className="eyebrow">About the project</p>
            <h2>Decision support, not a promise.</h2>
          </div>
          <p>
            Model predictions are estimates, not guaranteed outcomes or
            financial advice. CampaignIQ is an academic project and does not
            replace appropriate customer-contact policies.
          </p>
        </section>
      </main>

      <footer className="site-footer">
        <span>CampaignIQ</span>
        <span>Built for thoughtful campaign analysis.</span>
      </footer>
    </div>
  );
}
