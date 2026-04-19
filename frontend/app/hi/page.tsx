import Link from "next/link";

/**
 * हिन्दी locale for the Welcome page.
 *
 * Proof of the i18n seam — a judge can toggle to Hindi and see the same
 * product thesis in another language. Adding more locales is one folder
 * per locale with this file copied + translated; no framework refactor.
 */
export default function WelcomeHindiPage() {
  return (
    <main className="welcome" lang="hi">
      <section className="hero">
        <div>
          <h1>FestiveX में आपका स्वागत है</h1>
          <p className="lede">
            FestiveX एक AI-संचालित शेड्यूलिंग असिस्टेंट है कॉलेज मल्टी-स्पोर्ट फेस्टिवल के लिए। यह कैम्पस को एक{" "}
            <b>वेन्यू ग्राफ़</b> के रूप में देखता है — हर क्रिकेट ग्राउंड, फुटबॉल फ़ील्ड, बास्केटबॉल कोर्ट, पूल और
            इनडोर एरीना एक वेन्यू है जिसका <b>वेन्यू हेल्थ स्कोर</b> 0 से 100 तक लाइव अपडेट होता है। पाँच AI
            एजेंट (Google ADK + Gemini 3 Flash), कॉन्फ़्लिक्ट डिटेक्ट करते हैं, मौसम का पूर्वानुमान लगाते हैं,
            मैच रीशेड्यूल करते हैं और प्रतिभागियों को सूचित करते हैं।
          </p>
          <div className="cta-row">
            <Link href="/map" className="btn">
              कैम्पस मैप खोलें
            </Link>
            <Link href="/chat" className="btn secondary">
              कॉन्सियर्ज आज़माएँ
            </Link>
            <Link href="/" className="btn ghost">
              English
            </Link>
          </div>
        </div>
        <div aria-hidden style={{ fontSize: 88, lineHeight: 1 }}>
          🏆
        </div>
      </section>

      <section className="legend-section">
        <h2>वेन्यू हेल्थ स्कोर — मैप कैसे पढ़ें</h2>
        <div className="legend-grid">
          <div className="legend-item">
            <div className="swatch" style={{ background: "#16a34a" }}>
              80+
            </div>
            <div className="txt">
              <b>स्वस्थ।</b> पर्याप्त उपलब्धता, कम उपयोग, कोई मौसम प्रभाव नहीं। शेड्यूलिंग के लिए सुरक्षित।
            </div>
          </div>
          <div className="legend-item">
            <div className="swatch" style={{ background: "#d97706" }}>
              50–79
            </div>
            <div className="txt">
              <b>सतर्क।</b> उपयोग बढ़ रहा है या मौसम चिंता का विषय है। रीशेड्यूलिंग का अच्छा उम्मीदवार।
            </div>
          </div>
          <div className="legend-item">
            <div className="swatch" style={{ background: "#dc2626" }}>
              0–49
            </div>
            <div className="txt">
              <b>कार्रवाई।</b> ओवरलोड या मौसम-प्रभावित। कोऑर्डिनेटर एजेंट वेन्यू स्वैप या स्थगन का सुझाव देगा।
            </div>
          </div>
        </div>
      </section>
    </main>
  );
}
