# Local Web Application Security Testing Guide

A comprehensive guide for testing React, Angular, Ionic, and other modern web applications using the Kali MCP Server.

---

## Table of Contents

- [Overview](#overview)
- [Pre-Testing Checklist](#pre-testing-checklist)
- [Framework-Specific Testing](#framework-specific-testing)
- [Testing Workflows](#testing-workflows)
- [Common Vulnerabilities in Modern Web Apps](#common-vulnerabilities-in-modern-web-apps)
- [Tool Selection Guide](#tool-selection-guide)
- [Detailed Testing Procedures](#detailed-testing-procedures)
- [Results Interpretation](#results-interpretation)
- [Remediation Guide](#remediation-guide)

---

## Overview

### Why Test Locally?

Testing during development (shift-left security) allows you to:

- Catch vulnerabilities before production
- Fix issues when they're cheapest to address
- Build security into your development workflow
- Avoid costly post-deployment patches
- Learn secure coding practices

### Testing Philosophy

**Test Early, Test Often**

- Run quick checks during development
- Deep scans before major releases
- Continuous testing in CI/CD pipeline

---

## Pre-Testing Checklist

### 1. Prepare Your Environment

```bash
# Ensure your dev server is running
npm start        # React/Angular
ionic serve      # Ionic
# or
yarn dev
npm run dev
```

**Typical URLs:**

- React (Create React App): `http://localhost:3000`
- Angular: `http://localhost:4200`
- Ionic: `http://localhost:8100`
- Next.js: `http://localhost:3000`
- Vue.js: `http://localhost:8080`

### 2. Build the Docker Image

```bash
cd /path/to/kali-mcp-server
docker build -t kali-mcp:latest .
```

### 3. Restart Your MCP Client

Close and reopen Cursor/Claude Desktop to load the updated tools.

### 4. Identify Test Scope

What to include:

- All public endpoints
- Authentication flows
- API endpoints
- Form submissions
- File uploads
- Third-party integrations

What to exclude:

- Third-party CDN resources
- External APIs (unless you own them)
- Production environments

---

## Framework-Specific Testing

### React Applications

**Common Security Issues:**

- XSS via `dangerouslySetInnerHTML`
- Exposed API keys in client code
- Vulnerable npm packages
- Missing security headers
- Insecure local storage usage

**Recommended Testing Order:**

```javascript
// 1. Check for vulnerable JavaScript libraries (CRITICAL)
retirejs_scan({
  target: 'http://localhost:3000',
});

// 2. Verify security headers
security_headers_check({
  target: 'http://localhost:3000',
});

// 3. Test API endpoints for SQL injection
sqlmap_scan({
  target: 'http://localhost:3000/api/users?id=1',
  level: 2,
  risk: 1,
});

// 4. Comprehensive vulnerability scan
zap_scan({
  target: 'http://localhost:3000',
  scan_type: 'baseline',
});

// 5. Fast template-based checks
nuclei_scan({
  target: 'http://localhost:3000',
  templates: 'exposures,misconfigurations',
  severity: 'medium,high,critical',
});
```

**React-Specific Checks:**

Look for in scan results:

- `.env` file exposure (`http://localhost:3000/.env`)
- Source maps in production (`*.map` files)
- `REACT_APP_*` environment variables in bundle
- Unprotected admin routes
- Missing CORS configuration

---

### Angular Applications

**Common Security Issues:**

- XSS via improper sanitization
- Exposed environment files
- Injectable vulnerabilities
- Route guard bypasses
- Insecure HTTP interceptors

**Recommended Testing Order:**

```javascript
// 1. Check dependencies (Angular has MANY)
retirejs_scan({
  target: 'http://localhost:4200',
});

// 2. Security headers (especially CSP for Angular)
security_headers_check({
  target: 'http://localhost:4200',
});

// 3. Test all API endpoints
sqlmap_scan({
  target: 'http://localhost:4200/api/products?category=electronics',
  level: 2,
  risk: 1,
});

// 4. Deep scan with ZAP (better for complex SPAs)
zap_scan({
  target: 'http://localhost:4200',
  scan_type: 'baseline',
});

// 5. Nuclei for misconfigurations
nuclei_scan({
  target: 'http://localhost:4200',
  templates: 'cves,exposures,misconfigurations',
  severity: 'high,critical',
});
```

**Angular-Specific Checks:**

Look for:

- `environment.ts` exposure
- `angular.json` configuration leaks
- Unprotected lazy-loaded modules
- Missing route guards
- Development mode in production

---

### Ionic Applications

**Common Security Issues:**

- Cordova plugin vulnerabilities
- Insecure data storage
- Certificate pinning issues
- Deep link vulnerabilities
- WebView security misconfigurations

**Recommended Testing Order:**

```javascript
// 1. JavaScript library vulnerabilities (Ionic + Cordova)
retirejs_scan({
  target: 'http://localhost:8100',
});

// 2. Security headers
security_headers_check({
  target: 'http://localhost:8100',
});

// 3. API security (Ionic apps are API-heavy)
sqlmap_scan({
  target: 'http://localhost:8100/api/v1/auth/login',
  data: 'username=test&password=test',
  level: 3,
  risk: 2,
});

// 4. Comprehensive scan
zap_scan({
  target: 'http://localhost:8100',
  scan_type: 'api', // Ionic is often API-focused
});

// 5. Nuclei for mobile-specific issues
nuclei_scan({
  target: 'http://localhost:8100',
  templates: 'exposures,misconfigurations,tokens',
  severity: 'critical,high',
});
```

**Ionic-Specific Checks:**

Look for:

- Cordova plugin CVEs
- Exposed Firebase/AWS credentials
- Insecure deep link handlers
- localStorage with sensitive data
- Missing SSL certificate validation

---

### Vue.js Applications

**Common Security Issues:**

- XSS via `v-html`
- Vuex state exposure
- Exposed `.env` files
- Client-side routing vulnerabilities

**Recommended Testing Order:**

```javascript
// 1. Dependency check
retirejs_scan({
  target: 'http://localhost:8080',
});

// 2. Headers check
security_headers_check({
  target: 'http://localhost:8080',
});

// 3. API testing
sqlmap_scan({
  target: 'http://localhost:8080/api/search?q=test',
  level: 2,
});

// 4. Full scan
zap_scan({
  target: 'http://localhost:8080',
  scan_type: 'baseline',
});

// 5. Nuclei checks
nuclei_scan({
  target: 'http://localhost:8080',
  templates: 'exposures,misconfigurations',
  severity: 'high,critical',
});
```

---

### Next.js / SSR Applications

**Special Considerations:**

Next.js has both client and server components, requiring different testing approaches.

```javascript
// 1. Check all dependencies (server + client)
retirejs_scan({
  target: 'http://localhost:3000',
});

// 2. Security headers (Next.js has better defaults)
security_headers_check({
  target: 'http://localhost:3000',
});

// 3. Test API routes (Next.js specific)
sqlmap_scan({
  target: 'http://localhost:3000/api/users',
  level: 3,
  risk: 2,
});

// 4. Test server-side rendered pages
zap_scan({
  target: 'http://localhost:3000',
  scan_type: 'full', // More thorough for SSR
});

// 5. Check for Next.js specific issues
nuclei_scan({
  target: 'http://localhost:3000',
  templates: 'cves,exposures,misconfigurations',
  severity: 'critical,high,medium',
});

// 6. If using HTTPS locally
testssl_scan({
  target: 'https://localhost:3000',
});
```

---

## Testing Workflows

### Quick Daily Check (5 minutes)

Perfect for running during development.

```javascript
// Morning security check
const target = 'http://localhost:3000';

// 1. Headers (30 seconds)
security_headers_check({ target });

// 2. Dependencies (2 minutes)
retirejs_scan({ target });

// Done! Continue coding with peace of mind.
```

**When to run:** Every morning, after major dependency updates

---

### Pre-Commit Testing (15 minutes)

Run before committing major features.

```javascript
const target = 'http://localhost:3000';

// 1. Security headers
security_headers_check({ target });

// 2. Vulnerable libraries
retirejs_scan({ target });

// 3. Quick API check
sqlmap_scan({
  target: `${target}/api/main-endpoint`,
  level: 1,
  risk: 1,
});

// 4. Fast nuclei scan
nuclei_scan({
  target,
  templates: 'exposures',
  severity: 'critical,high',
});
```

**When to run:** Before git commit, after new API endpoints

---

### Weekly Deep Scan (45-60 minutes)

Comprehensive security assessment.

```javascript
const target = 'http://localhost:3000';

// 1. Security posture
security_headers_check({ target });

// 2. Dependency audit
retirejs_scan({ target });

// 3. SQL injection testing (all endpoints)
sqlmap_scan({
  target: `${target}/api/users?id=1`,
  level: 3,
  risk: 2,
});

sqlmap_scan({
  target: `${target}/api/search`,
  data: 'query=test&filter=all',
  level: 3,
  risk: 2,
});

// 4. Comprehensive OWASP ZAP scan
zap_scan({
  target,
  scan_type: 'full',
});

// 5. Template-based vulnerability detection
nuclei_scan({
  target,
  templates: 'cves,exposures,misconfigurations,tokens',
  severity: 'critical,high,medium',
});

// 6. SSL/TLS (if applicable)
testssl_scan({
  target: 'https://localhost:8443',
});
```

**When to run:** Weekly, before major releases, after framework updates

---

### Pre-Production Testing (90-120 minutes)

Before deploying to production or staging.

```javascript
const target = 'http://localhost:3000';

// 1. Connect via VPN for anonymity
vpn_connect({ server: 'se got' });
vpn_status({ verbose: true });

// 2. Full security assessment
security_headers_check({ target });
retirejs_scan({ target });

// 3. Aggressive SQL injection testing
sqlmap_scan({
  target: `${target}/api/users?id=1`,
  level: 5,
  risk: 3,
});

// 4. Complete ZAP scan
zap_scan({
  target,
  scan_type: 'full',
});

// 5. Comprehensive nuclei scan
nuclei_scan({
  target,
  templates: 'cves,exposures,misconfigurations,tokens,miscellaneous',
  severity: 'critical,high,medium,low',
});

// 6. SSL/TLS testing
testssl_scan({
  target: 'https://localhost:8443',
});

// 7. Network reconnaissance
nmap_scan({
  target: 'localhost',
  scan_type: 'full',
  ports: '1-65535',
});

// 8. Directory enumeration
dirb_scan({
  target,
});

// 9. Disconnect VPN
vpn_disconnect();
```

**When to run:** Before production deployment, major version releases

---

## Common Vulnerabilities in Modern Web Apps

### 1. Cross-Site Scripting (XSS)

**How it happens:**

- Using `dangerouslySetInnerHTML` in React
- `v-html` in Vue without sanitization
- `[innerHTML]` in Angular
- User input in templates

**Detection:**
ZAP scan will find most XSS vulnerabilities.

**Fix:**

```javascript
// BAD
<div dangerouslySetInnerHTML={{__html: userInput}} />

// GOOD
<div>{userInput}</div>  // React auto-escapes

// Or use DOMPurify
import DOMPurify from 'dompurify';
<div dangerouslySetInnerHTML={{__html: DOMPurify.sanitize(userInput)}} />
```

---

### 2. SQL Injection

**How it happens:**

- Concatenating user input in SQL queries
- ORM misconfigurations
- Raw query execution

**Detection:**
SQLMap will automatically detect SQL injection.

**Fix:**

```javascript
// BAD (Node.js/Express)
db.query(`SELECT * FROM users WHERE id = ${req.params.id}`);

// GOOD - Use parameterized queries
db.query('SELECT * FROM users WHERE id = ?', [req.params.id]);

// GOOD - Use ORM
User.findByPk(req.params.id);
```

---

### 3. Sensitive Data Exposure

**How it happens:**

- API keys in client code
- `.env` files served publicly
- Console logs with secrets
- Unencrypted localStorage

**Detection:**

- Nuclei with `exposures` templates
- DIRB for `.env`, `.git` exposure
- Manual code review

**Fix:**

```javascript
// BAD
const API_KEY = 'sk_live_abc123';

// GOOD - Use backend proxy
// Client calls your backend, backend uses the key
fetch('/api/proxy/external-service');

// Backend (keep secrets here)
const API_KEY = process.env.API_KEY;
```

---

### 4. Broken Authentication

**How it happens:**

- Weak JWT secrets
- No token expiration
- Client-side auth validation
- Session fixation

**Detection:**

- JWT security test tool
- SQLMap on auth endpoints
- ZAP authentication tests

**Fix:**

```javascript
// BAD
localStorage.setItem('isAdmin', 'true');

// GOOD - Server-side validation
const token = jwt.sign({ userId, role }, SECRET, { expiresIn: '1h' });
// Always verify on server!
```

---

### 5. Insecure Dependencies

**How it happens:**

- Not updating packages
- Using packages with known CVEs
- Deprecated libraries

**Detection:**
retire.js finds vulnerable dependencies.

**Fix:**

```bash
# Check for vulnerabilities
npm audit

# Fix automatically
npm audit fix

# Or update specific package
npm update vulnerable-package
```

---

### 6. Missing Security Headers

**How it happens:**

- Default server configuration
- Not configuring web server
- Development mode in production

**Detection:**
security_headers_check shows missing headers.

**Fix (Next.js example):**

```javascript
// next.config.js
module.exports = {
  async headers() {
    return [
      {
        source: '/:path*',
        headers: [
          {
            key: 'X-Frame-Options',
            value: 'DENY',
          },
          {
            key: 'X-Content-Type-Options',
            value: 'nosniff',
          },
          {
            key: 'Strict-Transport-Security',
            value: 'max-age=31536000; includeSubDomains',
          },
          {
            key: 'Content-Security-Policy',
            value: "default-src 'self'; script-src 'self' 'unsafe-inline'",
          },
        ],
      },
    ];
  },
};
```

---

### 7. CORS Misconfigurations

**How it happens:**

- Allowing all origins (`*`)
- Not validating origin
- Credentials with wildcard

**Detection:**
ZAP and Nuclei detect CORS issues.

**Fix:**

```javascript
// BAD
app.use(cors({ origin: '*', credentials: true }));

// GOOD
app.use(
  cors({
    origin: ['https://myapp.com', 'https://staging.myapp.com'],
    credentials: true,
  })
);
```

---

### 8. Insecure Direct Object References (IDOR)

**How it happens:**

- Not checking ownership
- Predictable IDs
- Client-side authorization

**Detection:**
SQLMap and ZAP can find IDOR.

**Fix:**

```javascript
// BAD
app.get('/api/documents/:id', (req, res) => {
  const doc = await Document.findById(req.params.id);
  res.json(doc);  // Anyone can access any document!
});

// GOOD
app.get('/api/documents/:id', auth, async (req, res) => {
  const doc = await Document.findOne({
    _id: req.params.id,
    userId: req.user.id  // Verify ownership
  });
  if (!doc) return res.status(404).send();
  res.json(doc);
});
```

---

## Tool Selection Guide

### When to Use Each Tool

| Tool                       | Best For              | Speed      | Thoroughness |
| -------------------------- | --------------------- | ---------- | ------------ |
| **security_headers_check** | Quick health check    | ⚡⚡⚡⚡⚡ | ⭐⭐         |
| **retirejs_scan**          | Dependency audit      | ⚡⚡⚡⚡   | ⭐⭐⭐⭐     |
| **sqlmap_scan**            | Database security     | ⚡⚡       | ⭐⭐⭐⭐⭐   |
| **zap_scan**               | Comprehensive testing | ⚡⚡       | ⭐⭐⭐⭐⭐   |
| **nuclei_scan**            | CVE detection         | ⚡⚡⚡⚡   | ⭐⭐⭐⭐     |
| **testssl_scan**           | SSL/TLS config        | ⚡⚡⚡     | ⭐⭐⭐⭐     |

### Tool Combinations

**Fastest (< 5 min):**

```javascript
security_headers_check + retirejs_scan;
```

**Balanced (15-20 min):**

```javascript
security_headers_check + retirejs_scan + nuclei_scan;
```

**Comprehensive (45-60 min):**

```javascript
All tools with aggressive settings
```

---

## Detailed Testing Procedures

### Testing Authentication & Authorization

```javascript
const target = 'http://localhost:3000';

// 1. Test login endpoint for SQL injection
sqlmap_scan({
  target: `${target}/api/login`,
  data: 'email=test@test.com&password=password123',
  level: 3,
  risk: 2,
});

// 2. Test JWT security
jwt_security_test({
  token: 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...',
  endpoint: `${target}/api/protected`,
});

// 3. Test registration for vulnerabilities
sqlmap_scan({
  target: `${target}/api/register`,
  data: 'email=new@test.com&password=pass&confirmPassword=pass',
  level: 2,
});
```

---

### Testing API Endpoints

```javascript
const baseUrl = 'http://localhost:3000/api';

// Test each endpoint type

// GET with parameters
sqlmap_scan({
  target: `${baseUrl}/users?role=admin&status=active`,
  level: 2,
  risk: 1,
});

// POST with JSON
sqlmap_scan({
  target: `${baseUrl}/products`,
  data: 'name=test&price=99.99&category=electronics',
  level: 3,
  risk: 2,
});

// PUT/UPDATE
sqlmap_scan({
  target: `${baseUrl}/users/123`,
  data: 'name=John&email=john@example.com',
  level: 2,
});
```

---

### Testing File Uploads

```javascript
// Use ZAP for file upload testing
zap_scan({
  target: 'http://localhost:3000/upload',
  scan_type: 'baseline',
});

// Check for common issues manually:
// - Upload of executable files (.exe, .sh)
// - Path traversal (../../etc/passwd)
// - XXE attacks in XML uploads
// - SSRF via image URLs
// - Large file DoS
```

---

### Testing Third-Party Integrations

```javascript
// Check for exposed API keys
nuclei_scan({
  target: 'http://localhost:3000',
  templates: 'tokens,exposures',
  severity: 'critical,high',
});

// Test OAuth flows
zap_scan({
  target: 'http://localhost:3000/auth/callback',
  scan_type: 'baseline',
});
```

---

## Results Interpretation

### Understanding retire.js Output

```
Vulnerability found: jquery 2.1.4
Known vulnerabilities: CVE-2015-9251 (Medium)
Upgrade to: 3.5.0 or later
```

**Action:** Update package immediately if Medium or above.

---

### Understanding SQLMap Output

```
Parameter 'id' is vulnerable to SQL injection
Database: MySQL 5.7.31
```

**Action:** CRITICAL - Fix immediately before any deployment.

---

### Understanding ZAP Output

```
Alert: X-Frame-Options Header Not Set
Risk: Medium
Confidence: Medium
```

**Action:** Add security headers (see fixes above).

---

### Understanding Nuclei Output

```
[CVE-2021-44228][critical] Log4j RCE
[exposed-env][high] .env file accessible
```

**Action:**

- Critical: Drop everything and fix
- High: Fix before next release
- Medium: Fix within sprint
- Low: Backlog item

---

## Remediation Guide

### Priority Matrix

| Severity | Exploitability | Priority | Timeline        |
| -------- | -------------- | -------- | --------------- |
| Critical | Easy           | P0       | Fix immediately |
| High     | Easy           | P0       | Fix today       |
| High     | Medium         | P1       | Fix this week   |
| Medium   | Easy           | P1       | Fix this sprint |
| Medium   | Hard           | P2       | Fix next sprint |
| Low      | Any            | P3       | Backlog         |

---

### Common Fixes Checklist

**Quick Wins (< 1 hour):**

- [ ] Add security headers
- [ ] Update vulnerable packages
- [ ] Remove console.logs with sensitive data
- [ ] Remove commented credentials
- [ ] Enable HTTPS locally

**Medium Effort (1-4 hours):**

- [ ] Implement CSP properly
- [ ] Add input validation
- [ ] Implement rate limiting
- [ ] Add CSRF tokens
- [ ] Sanitize user input

**High Effort (1+ days):**

- [ ] Refactor authentication
- [ ] Implement proper authorization
- [ ] Add encryption for sensitive data
- [ ] Redesign file upload
- [ ] Implement security audit logging

---

## Best Practices

### 1. Test in Development Environment

Always test on `localhost` or dev environment, never in production without explicit authorization.

### 2. Automate Testing

Add security testing to CI/CD:

```yaml
# .github/workflows/security.yml
name: Security Scan
on: [push, pull_request]
jobs:
  security:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Run retire.js
        run: npm audit
      - name: Security headers
        run: # Add your MCP security testing
```

### 3. Track Vulnerabilities

Create issues for each finding:

- Title: [SECURITY] Brief description
- Priority: Based on severity
- Labels: security, vulnerability
- Assign: Responsible developer

### 4. Retest After Fixes

Always verify the fix worked:

```javascript
// After fixing SQL injection in /api/users
sqlmap_scan({
  target: 'http://localhost:3000/api/users?id=1',
  level: 3,
  risk: 2,
});
// Should show: No vulnerabilities found
```

### 5. Document Security Decisions

Keep a SECURITY.md in your repo documenting:

- Security testing procedures
- Known issues and mitigations
- Security contact info
- Responsible disclosure policy

---

## Appendix: Framework-Specific Resources

### React Security Resources

- [React Security Best Practices](https://react.dev/learn/security)
- Create React App Security Guide
- Next.js Security Headers

### Angular Security Resources

- [Angular Security Guide](https://angular.io/guide/security)
- Angular XSS Prevention
- Angular CSRF Protection

### Ionic Security Resources

- [Ionic Security Best Practices](https://ionicframework.com/docs/security)
- Cordova Security Guide
- Capacitor Security

---

## Quick Reference Card

```javascript
// === DAILY (5 min) ===
security_headers_check({ target: 'http://localhost:3000' });
retirejs_scan({ target: 'http://localhost:3000' });

// === WEEKLY (60 min) ===
// + above, plus:
sqlmap_scan({ target: 'http://localhost:3000/api/endpoint', level: 3 });
zap_scan({ target: 'http://localhost:3000', scan_type: 'baseline' });
nuclei_scan({ target: 'http://localhost:3000', templates: 'cves,exposures' });

// === PRE-RELEASE (120 min) ===
// + above with aggressive settings
// + testssl_scan if using HTTPS
// + manual security review
```

---

**Remember:** Security is not a one-time task. Make it part of your development workflow!

**Version:** 1.0
**Last Updated:** October 2024
**License:** Educational use
