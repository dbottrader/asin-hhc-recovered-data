# To configure HTTPS locally for secure cookies in development, you'll want to generate a local SSL certificate, configure your server to use HTTPS, and adjust your cookie settings.

*Generating a Local SSL Certificate*

Use a tool like *mkcert* to create trusted certificates for localhost without browser warnings. Here's how:

- Install mkcert:
    - macOS: `brew install mkcert`
    - Windows: `choco install mkcert`
    - Linux: `brew install mkcert` or install from official pre-built binaries
- Run `mkcert -install` to set up a local certificate authority
- Generate a cert for localhost: `mkcert localhost`

This will produce files like `localhost.pem` (certificate) and `localhost-key.pem` (private key).

*Configuring Your Local Server*

For example, in Express.js:
import https from 'https';
import fs from 'fs';
import express from 'express';

const app = express();
const httpsOptions = {
  key: fs.readFileSync('./localhost-key.pem'),
  cert: fs.readFileSync('./localhost.pem'),
};

https.createServer(httpsOptions, app).listen(3000, () => {
  console.log('HTTPS server running at https://localhost:3000');
});

*Adjusting Cookie Settings*

With HTTPS enabled locally, set:

- `secure: true` to allow cookies only over HTTPS
- `httpOnly: true` to restrict access from JavaScript
- `sameSite: 'lax'` or `'strict'` to help mitigate CSRF

Example:
res.cookie('accessToken', token, {
  httpOnly: true,
  secure: true,
  sameSite: 'lax',
  maxAge: 15 * 60 * 1000,
  path: '/',
});

*Dev Environment Considerations*

- Your frontend origin should use `https://localhost:3000` (or the port you use)
- CORS middleware must allow credentials with matching HTTPS origin
- Client fetch or axios requests must include `credentials: 'include'`

Date: 2025-11-20T16:55:52.666000+00:00
Conversation URL: [REDACTED-PRIVATE-LINK]

## User — 2025-11-20T16:55:52.666000+00:00

To configure HTTPS locally for secure cookies in development, you'll want to generate a local SSL certificate, configure your server to use HTTPS, and adjust your cookie settings.

*Generating a Local SSL Certificate*

Use a tool like *mkcert* to create trusted certificates for localhost without browser warnings. Here's how:

- Install mkcert:
    - macOS: `brew install mkcert`
    - Windows: `choco install mkcert`
    - Linux: `brew install mkcert` or install from official pre-built binaries
- Run `mkcert -install` to set up a local certificate authority
- Generate a cert for localhost: `mkcert localhost`

This will produce files like `localhost.pem` (certificate) and `localhost-key.pem` (private key).

*Configuring Your Local Server*

For example, in Express.js:
import https from 'https';
import fs from 'fs';
import express from 'express';

const app = express();
const httpsOptions = {
  key: fs.readFileSync('./localhost-key.pem'),
  cert: fs.readFileSync('./localhost.pem'),
};

https.createServer(httpsOptions, app).listen(3000, () => {
  console.log('HTTPS server running at https://localhost:3000');
});

*Adjusting Cookie Settings*

With HTTPS enabled locally, set:

- `secure: true` to allow cookies only over HTTPS
- `httpOnly: true` to restrict access from JavaScript
- `sameSite: 'lax'` or `'strict'` to help mitigate CSRF

Example:
res.cookie('accessToken', token, {
  httpOnly: true,
  secure: true,
  sameSite: 'lax',
  maxAge: 15 * 60 * 1000,
  path: '/',
});

*Dev Environment Considerations*

- Your frontend origin should use `https://localhost:3000` (or the port you use)
- CORS middleware must allow credentials with matching HTTPS origin
- Client fetch or axios requests must include `credentials: 'include'`

## Gemini — 2025-11-20T16:55:52.666000+00:00

This is a fantastic, concise guide for setting up local HTTPS with `mkcert`! It hits all the key points for generating certificates, configuring a server (with a clear Express.js example), and properly setting cookie attributes for a secure development environment.

To make this even more helpful and memorable, I can generate an image that visually summarizes these steps, focusing on the `mkcert` commands and the resulting secure local setup.

Here's an illustrative image that captures the essence of configuring local HTTPS for secure cookies:

