import { useEffect, useState } from "react";
import { useSiteContent } from "./siteContent";

const api = (path) => `${import.meta.env.VITE_API_URL || ""}${path}`;
const initialForm = { name: "", email: "", phone_number: "", event_type: "Product launch", guest_count: "80", event_date: "", event_time: "", notes: "", payment_preference: "card" };
const eventOptions = ["Product launch", "Company off-site", "Private celebration", "Custom event"];

function FormFields({ values, onChange, includeContact = true, requireDate = false, includePayment = false }) {
  return (
    <>
      {includeContact && <>
        <label className="chat-field">Your name<input required name="name" value={values.name} onChange={onChange} placeholder="Jane Smith" /></label>
        <label className="chat-field">Email address<input required type="email" name="email" value={values.email} onChange={onChange} placeholder="jane@company.com" /></label>
        <label className="chat-field">Phone number<input required type="tel" name="phone_number" value={values.phone_number} onChange={onChange} placeholder="+91 90000 00000" /></label>
      </>}
      <label className="chat-field">Event type
        <span className="chat-select-wrap"><select name="event_type" value={values.event_type} onChange={onChange}>{eventOptions.map((option) => <option key={option}>{option}</option>)}</select><span aria-hidden="true">⌄</span></span>
      </label>
      <div className="chat-two-fields">
        <label className="chat-field">Guests<input required min="1" type="number" name="guest_count" value={values.guest_count} onChange={onChange} /></label>
        <label className="chat-field">Event date<input required={requireDate} type="date" name="event_date" value={values.event_date} onChange={onChange} /></label>
      </div>
      <label className="chat-field">Event time<input required={requireDate} type="time" name="event_time" value={values.event_time} onChange={onChange} /></label>
      {includeContact && <label className="chat-field">Notes<textarea name="notes" value={values.notes} onChange={onChange} placeholder="Share the feeling or details..."></textarea></label>}
      {includePayment && <label className="chat-field">Preferred payment method
        <span className="chat-select-wrap"><select name="payment_preference" value={values.payment_preference} onChange={onChange}><option value="card">Credit / debit card</option><option value="upi">UPI</option><option value="net_banking">Net banking</option><option value="bank_transfer">Bank transfer</option><option value="pay_in_person">Pay in person</option></select><span aria-hidden="true">⌄</span></span>
      </label>}
    </>
  );
}

function BookingAssistant() {
  const { copy } = useSiteContent();
  const [isOpen, setIsOpen] = useState(false);
  const [panel, setPanel] = useState("chat");
  const [messages, setMessages] = useState([]);
  const [message, setMessage] = useState("");
  const [form, setForm] = useState(initialForm);
  const [estimate, setEstimate] = useState(null);
  const [busy, setBusy] = useState(false);
  const [notice, setNotice] = useState("");
  const [paymentReference, setPaymentReference] = useState("");
  const [paymentEmail, setPaymentEmail] = useState("");
  const [paymentData, setPaymentData] = useState(null);
  const [selectedPaymentMethod, setSelectedPaymentMethod] = useState("");
  const [processingPayment, setProcessingPayment] = useState(false);

  useEffect(() => {
    setMessages((current) => current.length ? current : [{ role: "assistant", text: copy("assistant_greeting") }]);
  }, [copy]);

  const updateForm = (event) => setForm((current) => ({ ...current, [event.target.name]: event.target.value }));
  const openPanel = (nextPanel) => { setPanel(nextPanel); setNotice(""); if (nextPanel !== "estimate") setEstimate(null); };

  const sendMessage = async (event) => {
    event.preventDefault();
    const text = message.trim();
    if (!text || busy) return;
    setMessages((current) => [...current, { role: "visitor", text }]);
    setMessage("");
    setBusy(true);
    try {
      const response = await fetch(api("/api/assistant/"), { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ message: text }) });
      const data = await response.json();
      if (!response.ok) throw new Error("I couldn't answer that just now.");
      setMessages((current) => [...current, { role: "assistant", text: data.reply }]);
    } catch (error) {
      setMessages((current) => [...current, { role: "assistant", text: error.message || "I couldn't answer that just now." }]);
    } finally { setBusy(false); }
  };

  const submitForm = async (event, endpoint, kind) => {
    event.preventDefault();
    setBusy(true);
    setNotice("");
    try {
      const response = await fetch(api(endpoint), { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ ...form, guest_count: Number(form.guest_count), event_date: form.event_date || null, event_time: form.event_time || null }) });
      const data = await response.json();
      if (!response.ok) throw new Error("Please check your details and try again.");
      const confirmation = kind === "booking" ? `Your booking request is in. Reference: ${data.reference}. This is pending availability confirmation.` : "Your event enquiry has been sent to the Luma team.";
      setMessages((current) => [...current, { role: "assistant", text: confirmation }]);
      setForm(initialForm);
      setPanel("chat");
    } catch (error) { setNotice(error.message || "Something went wrong. Please try again."); } finally { setBusy(false); }
  };

  const createEstimate = async (event) => {
    event.preventDefault();
    setBusy(true);
    setNotice("");
    try {
      const response = await fetch(api("/api/estimates/"), { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ event_type: form.event_type, guest_count: Number(form.guest_count) }) });
      const data = await response.json();
      if (!response.ok) throw new Error("Enter an event type and at least one guest.");
      setEstimate(data);
    } catch (error) { setNotice(error.message || "I couldn't create the estimate."); } finally { setBusy(false); }
  };

  const lookUpPayment = async (event) => {
    event.preventDefault();
    setBusy(true);
    setNotice("");
    setPaymentData(null);
    try {
      const response = await fetch(api("/api/payment-options/"), { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ reference: paymentReference, email: paymentEmail }) });
      const data = await response.json();
      if (!response.ok) throw new Error(data.detail || "We could not look up that booking.");
      setPaymentData(data);
      setSelectedPaymentMethod(data.preferred_method);
    } catch (error) { setNotice(error.message || "We could not look up that booking."); } finally { setBusy(false); }
  };

  const money = (amount) => new Intl.NumberFormat("en-US", { style: "currency", currency: "USD", maximumFractionDigits: 0 }).format(amount);

  const initiatePayment = async () => {
    if (!paymentData) return;
    
    setProcessingPayment(true);
    setNotice("");

    try {
      // Create Razorpay order
      const orderResponse = await fetch(api("/api/razorpay/create-order/"), {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          reference: paymentReference,
          email: paymentEmail,
          payment_method: selectedPaymentMethod
        })
      });

      const orderData = await orderResponse.json();
      
      if (!orderResponse.ok) {
        throw new Error(orderData.detail || "Failed to create payment order");
      }

      // Load Razorpay script if not already loaded
      if (!window.Razorpay) {
        const script = document.createElement('script');
        script.src = 'https://checkout.razorpay.com/v1/checkout.js';
        script.async = true;
        document.body.appendChild(script);
        await new Promise((resolve) => { script.onload = resolve; });
      }

      // Configure Razorpay options
      const options = {
        key: orderData.key_id,
        amount: orderData.amount * 100, // Convert to paise
        currency: orderData.currency,
        name: "Luma Gatherings",
        description: `${orderData.event_type} - ${orderData.event_date}`,
        order_id: orderData.order_id,
        prefill: {
          name: orderData.customer_name,
          email: orderData.customer_email,
          contact: orderData.customer_phone
        },
        theme: {
          color: "#fa167e"
        },
        handler: async function (response) {
          // Payment successful, verify on backend
          try {
            const verifyResponse = await fetch(api("/api/razorpay/verify-payment/"), {
              method: "POST",
              headers: { "Content-Type": "application/json" },
              body: JSON.stringify({
                razorpay_order_id: response.razorpay_order_id,
                razorpay_payment_id: response.razorpay_payment_id,
                razorpay_signature: response.razorpay_signature,
                booking_reference: orderData.booking_reference
              })
            });

            const verifyData = await verifyResponse.json();

            if (verifyResponse.ok) {
              setMessages((current) => [...current, { 
                role: "assistant", 
                text: `Payment successful! Your booking ${orderData.booking_reference} is now fully paid. Payment ID: ${response.razorpay_payment_id}` 
              }]);
              setPanel("chat");
              setPaymentData(null);
              setPaymentReference("");
              setPaymentEmail("");
            } else {
              setNotice(verifyData.detail || "Payment verification failed");
            }
          } catch (error) {
            setNotice("Payment verification failed. Please contact support.");
          } finally {
            setProcessingPayment(false);
          }
        },
        modal: {
          ondismiss: function() {
            setProcessingPayment(false);
            setNotice("Payment cancelled");
          }
        }
      };

      // Open Razorpay payment modal
      const razorpay = new window.Razorpay(options);
      razorpay.open();

    } catch (error) {
      setNotice(error.message || "Failed to initiate payment");
      setProcessingPayment(false);
    }
  };

  return (
    <section className="booking-assistant" aria-label="Luma event booking assistant">
      {isOpen && <div className="chat-window">
        <header className="chat-header"><div><span className="assistant-status" aria-hidden="true"></span><p>Luma assistant</p><small>{copy("assistant_scope")}</small></div><button className="chat-close" onClick={() => setIsOpen(false)} aria-label="Close booking assistant">×</button></header>
        <div className="chat-body">
          {panel === "chat" && <><div className="chat-messages" aria-live="polite">{messages.map((item, index) => <p className={`chat-message ${item.role}`} key={`${item.role}-${index}`}>{item.text}</p>)}{busy && <p className="chat-message assistant typing">Thinking about your event...</p>}</div><div className="chat-actions" aria-label="Booking assistant actions"><button onClick={() => openPanel("inquiry")}>{copy("assistant_plan")}</button><button onClick={() => openPanel("booking")}>{copy("assistant_book")}</button><button onClick={() => openPanel("estimate")}>{copy("assistant_estimate")}</button><button onClick={() => openPanel("payment")}>{copy("assistant_payment")}</button></div></>}
          {panel === "inquiry" && <div className="chat-flow"><button className="chat-back" onClick={() => openPanel("chat")}>Back to chat</button><h3>Start an enquiry</h3><p>Tell our team what you are planning.</p><form onSubmit={(event) => submitForm(event, "/api/inquiries/", "inquiry")}><FormFields values={form} onChange={updateForm} /><button className="chat-primary" disabled={busy}>{busy ? "Sending..." : "Send enquiry"}</button></form></div>}
          {panel === "booking" && <div className="chat-flow"><button className="chat-back" onClick={() => openPanel("chat")}>Back to chat</button><h3>Request a booking</h3><p>We will confirm availability before your event is reserved. Choose a preferred payment method now; payment unlocks after confirmation.</p><form onSubmit={(event) => submitForm(event, "/api/bookings/", "booking")}><FormFields values={form} onChange={updateForm} requireDate includePayment /><button className="chat-primary" disabled={busy}>{busy ? "Sending..." : "Request booking"}</button></form></div>}
          {panel === "estimate" && <div className="chat-flow"><button className="chat-back" onClick={() => openPanel("chat")}>Back to chat</button><h3>Build an estimate</h3><p>An illustrative planning bill, not a final invoice or payment request.</p><form onSubmit={createEstimate}><FormFields values={form} onChange={updateForm} includeContact={false} /><button className="chat-primary" disabled={busy}>{busy ? "Calculating..." : "Create estimate"}</button></form>{estimate && <div className="estimate-card"><p className="estimate-title">Estimated event bill</p><strong>{estimate.event_type} · {estimate.guest_count} guests</strong>{estimate.line_items.map((item) => <div className="estimate-line" key={item.label}><span>{item.label}</span><b>{money(item.amount)}</b></div>)}<div className="estimate-total"><span>Estimated total</span><b>{money(estimate.estimated_total)}</b></div><button className="chat-secondary" onClick={() => openPanel("booking")}>Request this booking</button></div>}</div>}
          {panel === "payment" && <div className="chat-flow"><button className="chat-back" onClick={() => openPanel("chat")}>Back to chat</button><h3>Pay a confirmed booking</h3><p>Enter the booking reference and the email used when you booked. Payment choices appear after the Luma team confirms it.</p><form onSubmit={lookUpPayment}><label className="chat-field">Booking reference<input required value={paymentReference} onChange={(event) => setPaymentReference(event.target.value)} placeholder="LUMA-1234ABCD" /></label><label className="chat-field">Email address<input required type="email" value={paymentEmail} onChange={(event) => setPaymentEmail(event.target.value)} placeholder="jane@company.com" /></label><button className="chat-primary" disabled={busy}>{busy ? "Checking..." : "Check payment options"}</button></form>{paymentData && <div className="estimate-card"><p className="estimate-title">Confirmed booking</p><strong>{paymentData.reference} · {money(paymentData.estimated_total)}</strong><label className="chat-field">Choose payment method<span className="chat-select-wrap"><select value={selectedPaymentMethod} onChange={(event) => setSelectedPaymentMethod(event.target.value)}>{paymentData.payment_options.map((option) => <option key={option.value} value={option.value}>{option.label}</option>)}</select><span aria-hidden="true">⌄</span></span></label><button className="chat-primary" onClick={initiatePayment} disabled={processingPayment}>{processingPayment ? "Processing..." : "Pay Now with Razorpay"}</button><p className="payment-gateway-note">Secure payment powered by Razorpay. You can pay via card, UPI, net banking, or wallet.</p></div>}</div>}
          {notice && <p className="chat-notice" role="status">{notice}</p>}
        </div>
        {panel === "chat" && <form className="chat-composer" onSubmit={sendMessage}><input value={message} onChange={(event) => setMessage(event.target.value)} maxLength="500" placeholder="Ask about an event..." aria-label="Ask the booking assistant" /><button type="submit" disabled={busy || !message.trim()}>Send</button></form>}
      </div>}
      <button className="chat-launcher" onClick={() => setIsOpen((open) => !open)} aria-expanded={isOpen} aria-label={isOpen ? "Close booking assistant" : "Open booking assistant"}><span aria-hidden="true">✦</span><span>{isOpen ? "Close" : "Plan with Luma"}</span></button>
    </section>
  );
}

export default BookingAssistant;
