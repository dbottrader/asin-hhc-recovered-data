const { useState } = React;
const { motion, AnimatePresence } = window["framer-motion"];

function HarmonyHorusPOP() {
  const [revealed, setRevealed] = useState(false);
  const [pulses, setPulses] = useState(0);

  const handleFlicker = () => {
    if (revealed) return;
    setPulses(p => Math.min(p + 1, 3));
    if (pulses >= 2) {
      setTimeout(() => setRevealed(true), 400);
    }
  };

  return (
    <div>
      <h1>Good morning — do you feel the harmony?</h1>

      <div onClick={handleFlicker} onMouseEnter={handleFlicker}>
        {!revealed && (
          <div>
            <FlickerDots pulses={pulses} />
            <p>Not yet… look closer 😉</p>
          </div>
        )}

        <AnimatePresence>
          {revealed && (
            <motion.div
              key="coin"
              initial={{ scale: 0.6, opacity: 0 }}
              animate={{ scale: 1, opacity: 1 }}
              transition={{ type: "spring", stiffness: 120, damping: 14 }}
              style={{ marginTop: "1rem" }}
            >
              <HorusCoin />
              <p style={{ marginTop: "0.5rem" }}>
                POP Token earned — Proof of Participation
              </p>
            </motion.div>
          )}
        </AnimatePresence>
      </div>
    </div>
  );
}

function FlickerDots({ pulses }) {
  return (
    <div style={{ position: "relative", width: "120px", height: "120px" }}>
      {[0, 1, 2].map(i => (
        <motion.div
          key={i}
          style={{
            position: "absolute",
            left: "50%",
            top: "50%",
            transform: "translate(-50%,-50%)"
          }}
          initial={{ opacity: 0.2, scale: 0.7 }}
          animate={{ opacity: pulses > i ? 0 : 0.5, scale: pulses > i ? 0.3 : 1 }}
          transition={{ duration: 0.5 }}
        >
          <div
            style={{
              width: "24px",
              height: "24px",
              borderRadius: "50%",
              background: "gold"
            }}
          />
        </motion.div>
      ))}
    </div>
  );
}

function HorusCoin() {
  return (
    <motion.div
      animate={{ rotate: 360 }}
      transition={{ duration: 12, repeat: Infinity, ease: "linear" }}
      style={{
        width: "200px",
        height: "200px",
        borderRadius: "50%",
        background: "radial-gradient(circle, #ffd966, #ffb84d)",
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
        boxShadow: "0 0 30px rgba(255,215,100,0.6)"
      }}
    >
      <svg viewBox="0 0 512 300" style={{ width: "70%", height: "70%" }}>
        <path d="M20,120 C120,40 360,40 492,120" fill="none" stroke="gold" strokeWidth="14" strokeLinecap="round"/>
        <path d="M50,170 C170,220 340,220 462,170" fill="none" stroke="gold" strokeWidth="10" strokeLinecap="round"/>
        <circle cx="260" cy="150" r="32" fill="none" stroke="gold" strokeWidth="10"/>
        <circle cx="260" cy="150" r="12" fill="gold"/>
        <path d="M305,205 C300,250 260,270