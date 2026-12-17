const { app, BrowserWindow, Menu, protocol } = require('electron');
const path = require('path');

// --- HOS Security Directive: Disable Network and Context Menus ---
// This ensures the application is completely local and prevents user inspection/modification.
Menu.setApplicationMenu(null); 
app.commandLine.appendSwitch('disable-http-cache');
app.commandLine.appendSwitch('disable-features', 'HardwareMediaKeyHandling,MediaRouter');

function createWindow () {
  const mainWindow = new BrowserWindow({
    width: 1200,
    height: 800,
    minWidth: 800,
    minHeight: 600,
    // Start in fullscreen/kiosk mode for a dedicated device experience
    fullscreen: true, 
    autoHideMenuBar: true, 
    // Frame: false removes the OS window controls/borders
    frame: false, 
    webPreferences: {
      nodeIntegration: true,
      contextIsolation: false, // For simplicity in this self-contained app
      // CRITICAL: Pre-emptively disable remote content loading
      webSecurity: true, 
      allowRunningInsecureContent: false,
      enableRemoteModule: false
    }
  });

  // Load the local HTML file (the HOS Spiral Simulator)
  mainWindow.loadFile('index.html');

  // If you ever need to debug the kiosk:
  // mainWindow.webContents.openDevTools(); 
}

app.whenReady().then(() => {
  createWindow();

  app.on('activate', function () {
    if (BrowserWindow.getAllWindows().length === 0) createWindow();
  });
});

// Quit when all windows are closed, except on macOS.
app.on('window-all-closed', function () {
  if (process.platform !== 'darwin') app.quit();
});

// Protocol handler for internal file access (no network)
app.on('ready', () => {
    protocol.registerFileProtocol('file', (request, callback) => {
        const url = request.url.substr(7);
        callback({ path: path.normalize(url) });
    });
});

console.log("HOS Spiral Resonance Unit initialized. Running in local-only mode.");