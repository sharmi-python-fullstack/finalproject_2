import { useEffect, useState } from "react";
import EventLanding from "./EventLanding";
import BookingAssistant from "./BookingAssistant";
import ContactOptions from "./ContactOptions";
import { useSiteContent } from "./siteContent";

const fallbackEvents = [
  {
    title: "Product launches",
    description: "High-energy reveals built for press, partners, and social momentum.",
    tag: "Brand experience",
  },
  {
    title: "Company off-sites",
    description: "Focused, memorable gatherings that get teams out of the ordinary.",
    tag: "Team culture",
  },
  {
    title: "Private celebrations",
    description: "Intimate dinners and milestone moments with every detail considered.",
    tag: "Social occasions",
  },
];

const defaultServices = [
  ["01", "Strategy & story", "A clear event point of view, audience journey, and creative direction."],
  ["02", "Design & production", "Spaces, staging, vendors, run-of-show, and all the details in between."],
  ["03", "Guest experience", "Thoughtful touchpoints that make arriving, gathering, and remembering effortless."],
];

function Sparkle({ className = "" }) {
  return <span className={`sparkle ${className}`} aria-hidden="true">✦</span>;
}

function LegacyApp() {
  const { copy } = useSiteContent();
  const services = defaultServices.map(([number, title, description], index) => [
    number,
    copy(`service_${index + 1}_title`) || title,
    copy(`service_${index + 1}_copy`) || description,
  ]);
  const [events, setEvents] = useState(fallbackEvents);
  const [menuOpen, setMenuOpen] = useState(false);
  const [formState, setFormState] = useState({ name: "", email: "", event_type: "", guest_count: "", event_date: "", notes: "" });
  const [status, setStatus] = useState({ kind: "", message: "" });
  const [isSubmitting, setIsSubmitting] = useState(false);

  useEffect(() => {
    fetch(`${import.meta.env.VITE_API_URL || ""}/api/events/`)
      .then((response) => (response.ok ? response.json() : Promise.reject()))
      .then((data) => Array.isArray(data) && setEvents(data))
      .catch(() => { /* Static fallback keeps the marketing page useful if the API is offline. */ });
  }, []);

  const scrollTo = (id) => {
    document.getElementById(id)?.scrollIntoView({ behavior: "smooth", block: "start" });
    setMenuOpen(false);
  };

  const updateForm = (event) => {
    const { name, value } = event.target;
    setFormState((current) => ({ ...current, [name]: value }));
  };

  const submitInquiry = async (event) => {
    event.preventDefault();
    setStatus({ kind: "", message: "" });
    setIsSubmitting(true);

    try {
      const response = await fetch(`${import.meta.env.VITE_API_URL || ""}/api/inquiries/`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ ...formState, guest_count: Number(formState.guest_count) }),
      });
      if (!response.ok) throw new Error("Unable to submit your inquiry.");
      setStatus({ kind: "success", message: "Thanks — your planning request is on its way." });
      setFormState({ name: "", email: "", event_type: "", guest_count: "", event_date: "", notes: "" });
    } catch {
      setStatus({ kind: "error", message: "We couldn't send that just now. Please try again shortly." });
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <main>
      <nav className="nav shell" aria-label="Main navigation">
        <button className="brand" onClick={() => scrollTo("top")} aria-label="Luma Gatherings home">
          <span className="brand-mark"><i></i><i></i><i></i></span>
          <span>{copy("site_name").split(" ")[0]}<br />{copy("site_name").split(" ").slice(1).join(" ")}</span>
        </button>
        <button className="menu-toggle" aria-expanded={menuOpen} onClick={() => setMenuOpen(!menuOpen)}>
          <span></span><span></span>
          <span className="sr-only">Toggle menu</span>
        </button>
        <div className={`nav-links ${menuOpen ? "is-open" : ""}`}>
          <button onClick={() => scrollTo("approach")}>{copy("nav_approach")}</button>
          <button onClick={() => scrollTo("formats")}>{copy("nav_formats")}</button>
          <button onClick={() => scrollTo("inquire")} className="nav-cta">{copy("nav_cta")}</button>
        </div>
      </nav>

      <section className="hero" id="top">
        <div className="hero-glow glow-one"></div>
        <div className="hero-glow glow-two"></div>
        <div className="hero-grid"></div>
        <div className="shell hero-content">
          <p className="eyebrow"><Sparkle /> {copy("hero_eyebrow")}</p>
          <h1>{copy("hero_title")}<br /><em>{copy("hero_emphasis")}</em></h1>
          <p className="hero-copy">{copy("hero_copy")}</p>
          <div className="hero-actions">
            <button className="button button-coral" onClick={() => scrollTo("inquire")}>{copy("hero_primary_cta")} <span>↗</span></button>
            <button className="text-button" onClick={() => scrollTo("formats")}>{copy("hero_secondary_cta")} <span>↓</span></button>
          </div>
          <div className="hero-detail detail-one"><span>01</span><strong>Big picture<br />to final toast</strong></div>
          <div className="hero-detail detail-two"><span className="orbit"></span><strong>Ideas with<br />gravity</strong></div>
        </div>
      </section>

      <section className="intro shell section" id="approach">
        <div className="intro-label"><span className="line"></span> {copy("intro_label")}</div>
        <div className="intro-content">
          <p className="display-copy">{copy("intro_headline")}</p>
          <div className="intro-side">
            <p>{copy("intro_copy")}</p>
            <button className="inline-link" onClick={() => scrollTo("inquire")}>{copy("intro_cta")} <span>↗</span></button>
          </div>
        </div>
      </section>

      <section className="services section">
        <div className="shell">
          <div className="section-heading"><p className="eyebrow ink"><Sparkle /> {copy("services_label")}</p><h2>{copy("services_title")}</h2></div>
          <div className="service-list">
            {services.map(([number, title, copy]) => <article className="service" key={number}>
              <span className="service-number">{number}</span><div><h3>{title}</h3><p>{copy}</p></div><span className="service-mark">✦</span>
            </article>)}
          </div>
        </div>
      </section>

      <section className="formats section" id="formats">
        <div className="shell">
          <div className="section-heading formats-heading"><p className="eyebrow ink"><Sparkle /> {copy("formats_label")}</p><h2>{copy("formats_title")}</h2><p>{copy("formats_copy")}</p></div>
          <div className="event-grid">
            {events.map((item, index) => <article className={`event-card event-${index + 1}`} key={item.title}>
              <div className="card-art"><span className="card-orb"></span><span className="card-line"></span><span className="card-dot"></span></div>
              <div className="event-copy"><p>{item.tag}</p><h3>{item.title}</h3><span>{item.description}</span></div>
            </article>)}
          </div>
        </div>
      </section>

      <section className="inquire" id="inquire">
        <div className="shell inquiry-layout">
          <div className="inquiry-intro"><p className="eyebrow light"><Sparkle /> {copy("inquiry_label")}</p><h2>{copy("inquiry_title")}<br /><em>{copy("inquiry_emphasis")}</em></h2><p>{copy("inquiry_copy")}</p><div className="inquiry-star">✦</div></div>
          <form className="inquiry-form" onSubmit={submitInquiry}>
            <label>Your name<input required name="name" value={formState.name} onChange={updateForm} placeholder="Jane Smith" /></label>
            <label>Email address<input required type="email" name="email" value={formState.email} onChange={updateForm} placeholder="jane@company.com" /></label>
            <div className="form-row"><label>What are you planning?<input required name="event_type" value={formState.event_type} onChange={updateForm} placeholder="Product launch" /></label><label>Guests<input required min="1" type="number" name="guest_count" value={formState.guest_count} onChange={updateForm} placeholder="100" /></label></div>
            <label>Ideal date <input type="date" name="event_date" value={formState.event_date} onChange={updateForm} /></label>
            <label>What should we know?<textarea name="notes" value={formState.notes} onChange={updateForm} placeholder="A little about the idea, the feeling, or the challenge..."></textarea></label>
            {status.message && <p className={`form-status ${status.kind}`} role="status">{status.message}</p>}
            <button className="button button-light" disabled={isSubmitting}>{isSubmitting ? "Sending…" : copy("inquiry_button")} <span>↗</span></button>
          </form>
        </div>
      </section>

      <footer className="footer shell"><button className="brand footer-brand" onClick={() => scrollTo("top")}><span className="brand-mark"><i></i><i></i><i></i></span><span>{copy("site_name").split(" ")[0]}<br />{copy("site_name").split(" ").slice(1).join(" ")}</span></button><p>{copy("footer_copy")}</p><span>© {new Date().getFullYear()} {copy("site_name")}</span></footer>
      <ContactOptions />
      <BookingAssistant />
    </main>
  );
}

function App() {
  return <EventLanding />;
}

export default App;
