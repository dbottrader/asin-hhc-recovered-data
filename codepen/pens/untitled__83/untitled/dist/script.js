const { motion } = window.framerMotion;
const QRCode = window.QRCode;

function HarmonyTemple() {
  return (
    <div style={{color:"white", textAlign:"center", padding:"40px", background:"#000"}}>
      <motion.div 
        animate={{ rotate: 360 }} 
        transition={{ repeat: Infinity, duration: 8, ease: "linear" }}
        style={{ width:200, height:200, margin:"auto" }}
      >
        <svg viewBox="0 0 100 100" width="100%" height="100%">
          <polygon points="50,5 95,90 5,90" fill="none" stroke="cyan" strokeWidth="3"/>
        </svg>
      </motion.div>
      <h2>Harmony Lock • 5D UI</h2>
      <QRCode value="bitcoin:3QjY3DCNDjivBpAx8dQtG6nCvcaVN2g661" size={128}/>
    </div>
  );
}

const root = ReactDOM.createRoot(document.getElementById("root"));
root.render(<HarmonyTemple/>);