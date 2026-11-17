import Hero from "@/components/Hero";
import WhatWeDo from "@/components/WhatWeDo";
import HowItWorks from "@/components/HowItWorks";
import LanguageSupport from "@/components/LanguageSupport";
import Chatbot from "@/components/Chatbot";
import Reveal from "@/components/Reveal";

export default function HomePage() {
  return (
    <>
      <Hero />
      <div className="chrome-rule section-shell" />
      <WhatWeDo />
      <HowItWorks />
      <LanguageSupport />

      <Reveal>
        <div className="section-shell">
          <div className="chrome-rule" />
        </div>
      </Reveal>

      <Chatbot />
    </>
  );
}
