import { useSiteContent } from "./siteContent";

function ContactOptions() {
  const { copy } = useSiteContent();
  const whatsAppNumber = copy("whatsapp_number").replace(/\D/g, "");
  const phoneNumber = copy("customer_care_number");

  return (
    <aside className="contact-options" aria-label="Quick contact options">
      <a className="contact-option whatsapp" href={`https://wa.me/${whatsAppNumber}?text=${encodeURIComponent(copy("whatsapp_message"))}`} target="_blank" rel="noreferrer"><span aria-hidden="true">◔</span><span>WhatsApp</span></a>
      <a className="contact-option phone" href={`tel:${phoneNumber.replace(/\s/g, "")}`}><span aria-hidden="true">☎</span><span>{copy("customer_care_label")}</span></a>
    </aside>
  );
}

export default ContactOptions;
