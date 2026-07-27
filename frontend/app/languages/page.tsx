const languages = ["English", "العربية", "Español", "Français", "Deutsch", "Русский", "Türkçe", "Português", "हिन्दी", "اردو", "فارسی"];

export default function LanguagesPage() {
  return (
    <main className="shell">
      <section className="card hero-main">
        <span className="eyebrow">Languages</span>
        <h1 className="title" style={{ maxWidth: "14ch" }}>Built for global reach.</h1>
        <p className="subtext">The bot and Mini App now have a locale layer with graceful fallback, so the platform can speak to users in the language they actually use.</p>
        <div className="feature-grid">
          {languages.map((language) => (
            <div className="feature-card" key={language}>
              <strong>{language}</strong>
              <span>Localized onboarding, promos, and secure chat prompts.</span>
            </div>
          ))}
        </div>
      </section>
    </main>
  );
}
