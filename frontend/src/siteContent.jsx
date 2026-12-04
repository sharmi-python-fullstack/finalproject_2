import { createContext, useContext, useEffect, useMemo, useState } from "react";

const defaults = {
  site_name: "Luma Gatherings",
  nav_approach: "Approach",
  nav_formats: "Event formats",
  nav_cta: "Start a conversation",
  hero_eyebrow: "Independent event studio",
  hero_title: "Make it a moment",
  hero_emphasis: "worth gathering for.",
  hero_copy: "Luma brings bold ideas and calm, meticulous production to gatherings people want to stay in.",
  hero_primary_cta: "Plan an event",
  hero_secondary_cta: "Explore our work",
  intro_label: "The Luma way",
  intro_headline: "We shape the energy in a room - so every guest feels they are exactly where they should be.",
  intro_copy: "From a first sketch to the last detail, our small, senior team pairs expressive creative with practical precision.",
  intro_cta: "Meet us at the table",
  services_label: "How we work",
  services_title: "One connected team. Every moving piece.",
  service_1_title: "Strategy & story",
  service_1_copy: "A clear event point of view, audience journey, and creative direction.",
  service_2_title: "Design & production",
  service_2_copy: "Spaces, staging, vendors, run-of-show, and all the details in between.",
  service_3_title: "Guest experience",
  service_3_copy: "Thoughtful touchpoints that make arriving, gathering, and remembering effortless.",
  formats_label: "Gather your people",
  formats_title: "Events with a point of view.",
  formats_copy: "Every celebration starts somewhere. Here are a few ways we can make yours feel unmistakably you.",
  inquiry_label: "Your next gathering",
  inquiry_title: "Tell us what",
  inquiry_emphasis: "you are imagining.",
  inquiry_copy: "Share a few details, and we will be in touch to explore what it could become.",
  inquiry_button: "Send inquiry",
  footer_copy: "For people who believe the best things happen when we come together.",
  whatsapp_number: "919000000000",
  whatsapp_message: "Hello Luma, I would like to plan an event.",
  customer_care_number: "+91 90000 00000",
  customer_care_label: "Customer care",
  assistant_greeting: "Hi, I'm Luma's booking assistant. I can help with this website, event bookings, enquiries, and estimates.",
  assistant_scope: "Event bookings only",
  assistant_plan: "Send an enquiry",
  assistant_book: "Book an event",
  assistant_estimate: "Get an estimate",
  assistant_payment: "Pay confirmed booking",
};

const SiteContentContext = createContext({ copy: (key, fallback = "") => defaults[key] || fallback || key, values: defaults });

export function WebsiteContentProvider({ children }) {
  const [values, setValues] = useState(defaults);

  useEffect(() => {
    fetch(`${import.meta.env.VITE_API_URL || ""}/api/website-text/`)
      .then((response) => (response.ok ? response.json() : Promise.reject()))
      .then((data) => setValues((current) => ({ ...current, ...data })))
      .catch(() => { /* Defaults keep the landing page readable when the API is offline. */ });
  }, []);

  const context = useMemo(() => ({ values, copy: (key, fallback = "") => values[key] || defaults[key] || fallback || key }), [values]);
  return <SiteContentContext.Provider value={context}>{children}</SiteContentContext.Provider>;
}

export function useSiteContent() {
  return useContext(SiteContentContext);
}
