import { useEffect, useState } from "react";
import BookingAssistant from "./BookingAssistant";
import ContactOptions from "./ContactOptions";
import { useSiteContent } from "./siteContent";

const api = (path) => `${import.meta.env.VITE_API_URL || ""}${path}`;

const navigation = [
  ["Home", "home"], ["About us", "about"], ["Corporate events", "corporate"], ["Wedding events", "weddings"],
  ["Private celebrations", "celebrations"], ["Services", "services"], ["Gallery", "gallery"], ["Contact us", "contact"],
];

const slides = [
  { image: "/images/hero-wedding.png", eyebrow: "Elegant celebrations", title: "Wedding events, beautifully orchestrated.", copy: "From venue styling to guest flow, we make each detail feel effortless." },
  { image: "/images/hero-corporate.png", eyebrow: "Impactful gatherings", title: "Corporate moments with real momentum.", copy: "Launches, conferences and off-sites produced with clarity, energy and control." },
  { image: "/images/hero-birthday.png", eyebrow: "Milestones made memorable", title: "Private celebrations with a point of view.", copy: "Birthdays, anniversaries and get-togethers crafted around the people in the room." },
];

const services = [
  { icon: "✦", title: "Venue curation", short: "Spaces that suit your guest list, occasion and mood.", long: "We shortlist, inspect and coordinate venues with practical layouts, accessibility, power, timing and guest-comfort requirements in mind." },
  { icon: "◌", title: "Design & decor", short: "Concept-led visual worlds that feel personal.", long: "Our styling plans connect florals, furniture, lighting, signage, stages and tables into one cohesive experience." },
  { icon: "◐", title: "Production", short: "Technical planning without on-the-day surprises.", long: "We manage staging, sound, lighting, screens, power, artists and run sheets so the experience stays on schedule." },
  { icon: "♡", title: "Hospitality", short: "Thoughtful guest moments from arrival to farewell.", long: "From registration and valet plans to catering coordination and guest support, we make your people feel anticipated." },
];

const eventTypes = [
  { id: "corporate", label: "Corporate events", number: "01", copy: "High-impact launches, leadership off-sites, award nights and conferences that carry your brand with confidence.", image: "/images/hero-corporate.png" },
  { id: "weddings", label: "Wedding events", number: "02", copy: "Layered, joyful celebrations where every tradition, guest and transition is handled with care.", image: "/images/hero-wedding.png" },
  { id: "celebrations", label: "Private celebrations", number: "03", copy: "Birthdays, anniversaries and intimate get-togethers with an atmosphere worth remembering.", image: "/images/hero-birthday.png" },
];

const initialInquiry = { name: "", email: "", phone_number: "", event_type: "Wedding event", guest_count: "", event_date: "", event_time: "", notes: "" };

function EventLanding() {
  const { copy } = useSiteContent();
  const [slide, setSlide] = useState(0);
  const [menuOpen, setMenuOpen] = useState(false);
  const [expandedService, setExpandedService] = useState(null);
  const [inquiry, setInquiry] = useState(initialInquiry);
  const [inquiryStatus, setInquiryStatus] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const menuItems = navigation.map(([label, id]) => [copy(`nav_${id}`, label), id]);
  const presentationSlides = slides.map((item, index) => ({
    ...item,
    eyebrow: copy(`slide_${index + 1}_eyebrow`, item.eyebrow),
    title: copy(`slide_${index + 1}_title`, item.title),
    copy: copy(`slide_${index + 1}_copy`, item.copy),
  }));

  useEffect(() => {
    const timer = window.setInterval(() => setSlide((current) => (current + 1) % presentationSlides.length), 6500);
    return () => window.clearInterval(timer);
  }, []);

  useEffect(() => {
    const observer = new IntersectionObserver((entries) => entries.forEach((entry) => entry.isIntersecting && entry.target.classList.add("in-view")), { threshold: 0.16 });
    document.querySelectorAll(".reveal").forEach((element) => observer.observe(element));
    return () => observer.disconnect();
  }, []);

  const goTo = (id) => {
    document.getElementById(id)?.scrollIntoView({ behavior: "smooth", block: "start" });
    setMenuOpen(false);
  };

  const sendInquiry = async (event) => {
    event.preventDefault();
    setSubmitting(true);
    setInquiryStatus("");
    try {
      const response = await fetch(api("/api/inquiries/"), { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ ...inquiry, guest_count: Number(inquiry.guest_count), event_date: inquiry.event_date || null, event_time: inquiry.event_time || null }) });
      if (!response.ok) throw new Error();
      setInquiryStatus("Thank you. We have received your enquiry and sent a confirmation to your email address.");
      setInquiry(initialInquiry);
    } catch { setInquiryStatus("We could not send that enquiry. Please try again or contact us by phone."); } finally { setSubmitting(false); }
  };

  return <main className="event-site">
    <header className="event-nav">
      <button className="event-brand" onClick={() => goTo("home")} aria-label="Luma Gatherings home"><span className="brand-orbit">LG</span><span>Luma<br />Gatherings</span></button>
      <button className="event-menu" aria-label="Toggle navigation" aria-expanded={menuOpen} onClick={() => setMenuOpen((open) => !open)}><i></i><i></i><i></i></button>
      <nav className={menuOpen ? "event-nav-links open" : "event-nav-links"} aria-label="Event website navigation">{menuItems.map(([label, id]) => <button key={id} onClick={() => goTo(id)}>{label}</button>)}</nav>
    </header>

    <section className="event-hero" id="home" aria-label="Featured event experiences">
      {presentationSlides.map((item, index) => <article key={item.title} className={index === slide ? "hero-slide active" : "hero-slide"} style={{ backgroundImage: `url(${item.image})` }}><div className="hero-scrim"></div><div className="hero-copy-wrap"><p>{item.eyebrow}</p><h1>{item.title}</h1><span>{item.copy}</span><button onClick={() => goTo("contact")}>{copy("slide_cta", "Request a quote")}</button></div></article>)}
      <div className="hero-controls"><button aria-label="Previous slide" onClick={() => setSlide((slide + presentationSlides.length - 1) % presentationSlides.length)}>‹</button><div>{presentationSlides.map((item, index) => <button className={index === slide ? "hero-dot active" : "hero-dot"} key={item.title} aria-label={`Show slide ${index + 1}`} onClick={() => setSlide(index)}></button>)}</div><button aria-label="Next slide" onClick={() => setSlide((slide + 1) % presentationSlides.length)}>›</button></div>
    </section>

    <section className="event-about section-dark" id="about"><div className="event-shell about-grid reveal"><div><p className="event-kicker">About Luma</p><h2>Events that feel like they could only be yours.</h2><p>We are a full-service event partner for people and brands who want more than a functional gathering. Our team pairs considered creative with hands-on planning, venue coordination and warm guest care.</p><button className="text-cta" onClick={() => goTo("services")}>Explore how we work</button></div><div className="about-image"><img src="/images/hero-wedding.png" alt="Elegant event setup" /></div></div></section>

    <section className="event-types event-shell section-space">{eventTypes.map((item) => <article className="event-type-card reveal" id={item.id} key={item.id}><div className="event-type-image"><img src={item.image} alt="" /><span>{item.number}</span></div><div><p className="event-kicker">{item.label}</p><h2>{item.copy}</h2><button onClick={() => goTo("contact")}>Plan this event</button></div></article>)}</section>

    <section className="benefits section-dark"><div className="event-shell"><p className="event-kicker centered">Why choose Luma</p><h2 className="section-title centered">A great event is felt in the details.</h2><div className="benefit-grid reveal">{[["✦", "Venue-fit first", "A setting that works beautifully for your guest count and story."], ["◈", "Senior production", "Clear planning, responsive coordination and confident delivery."], ["◌", "One connected team", "Creative, decor, vendors and guest operations in one place."], ["♡", "Guest-first hosting", "Thoughtful arrival, comfort and hospitality from start to finish."]].map(([icon, title, copy]) => <article key={title}><span>{icon}</span><h3>{title}</h3><p>{copy}</p></article>)}</div></div></section>

    <section className="services-showcase section-space" id="services"><div className="event-shell"><p className="event-kicker">Our services</p><h2 className="section-title">Everything connected, beautifully managed.</h2><div className="services-grid">{services.map((service, index) => <article className={expandedService === index ? "service-card expanded" : "service-card"} key={service.title}><span>{service.icon}</span><h3>{service.title}</h3><p>{service.short}</p>{expandedService === index && <p className="service-more">{service.long}</p>}<button onClick={() => setExpandedService(expandedService === index ? null : index)}>{expandedService === index ? "Show less" : "Read more"}</button></article>)}</div></div></section>

    <section className="gallery-band" id="gallery"><div className="gallery-track">{[...slides, ...slides].map((item, index) => <img key={`${item.image}-${index}`} src={item.image} alt="Luma event portfolio" />)}</div></section>
    <section className="sponsor-section section-dark"><div className="event-shell"><p className="event-kicker centered">Partner showcase</p><h2 className="section-title centered">Your trusted partners, in motion.</h2><p className="sponsor-note">Illustrative sponsor space for your approved partners.</p><div className="marquee"><div>{["Your Logo", "Partner One", "Partner Two", "Venue Partner", "Media Partner", "Your Logo", "Partner One", "Partner Two", "Venue Partner", "Media Partner"].map((name, index) => <span key={`${name}-${index}`}>{name}</span>)}</div></div></div></section>

    <section className="testimonial-section"><div className="event-shell reveal"><p className="event-kicker centered">Client experience</p><blockquote>“Our event felt personal, organised and surprisingly calm — even with every detail moving at once.”</blockquote><p className="testimonial-caption">Sample client feedback — replace with approved testimonials in admin.</p></div></section>

    <section className="contact-section" id="contact"><div className="event-shell contact-grid"><div><p className="event-kicker">Start a conversation</p><h2>Tell us about the moment you are planning.</h2><p>Share your event basics. Our team will follow up with venue ideas, service options and the next practical steps.</p></div><form onSubmit={sendInquiry} className="event-inquiry-form"><div className="event-form-row"><label>Name<input required value={inquiry.name} onChange={(event) => setInquiry({ ...inquiry, name: event.target.value })} /></label><label>Email<input required type="email" value={inquiry.email} onChange={(event) => setInquiry({ ...inquiry, email: event.target.value })} /></label></div><div className="event-form-row"><label>Phone<input required type="tel" value={inquiry.phone_number} onChange={(event) => setInquiry({ ...inquiry, phone_number: event.target.value })} /></label><label>Guests<input required min="1" type="number" value={inquiry.guest_count} onChange={(event) => setInquiry({ ...inquiry, guest_count: event.target.value })} /></label></div><label>Event type<select value={inquiry.event_type} onChange={(event) => setInquiry({ ...inquiry, event_type: event.target.value })}><option>Wedding event</option><option>Corporate event</option><option>Birthday party</option><option>Get-together</option><option>Product launch</option><option>Other celebration</option></select></label><div className="event-form-row"><label>Event date<input type="date" value={inquiry.event_date} onChange={(event) => setInquiry({ ...inquiry, event_date: event.target.value })} /></label><label>Event time<input type="time" value={inquiry.event_time} onChange={(event) => setInquiry({ ...inquiry, event_time: event.target.value })} /></label></div><label>Your idea<textarea value={inquiry.notes} onChange={(event) => setInquiry({ ...inquiry, notes: event.target.value })} placeholder="Style, venue preference, services or anything important..."></textarea></label>{inquiryStatus && <p className="inquiry-message">{inquiryStatus}</p>}<button disabled={submitting}>{submitting ? "Sending..." : "Send enquiry"}</button></form></div></section>

    <footer className="event-footer"><div className="event-shell footer-grid"><div><button className="event-brand" onClick={() => goTo("home")}><span className="brand-orbit">LG</span><span>{copy("site_name", "Luma Gatherings").split(" ")[0]}<br />{copy("site_name", "Luma Gatherings").split(" ").slice(1).join(" ")}</span></button><p>{copy("footer_copy", "Venue, creative, production and hospitality for events people remember.")}</p></div><div><h3>Explore</h3>{menuItems.map(([label, id]) => <button key={id} onClick={() => goTo(id)}>{label}</button>)}</div><div><h3>Contact</h3><a href="tel:+919000000000">+91 90000 00000</a><a href="mailto:hello@lumagatherings.com">hello@lumagatherings.com</a><button onClick={() => goTo("contact")}>Send an enquiry</button></div></div><div className="footer-bottom event-shell"><span>© {new Date().getFullYear()} {copy("site_name", "Luma Gatherings")}</span><button onClick={() => goTo("home")}>Back to top</button></div></footer>
    <ContactOptions />
    <BookingAssistant />
  </main>;
}

export default EventLanding;
