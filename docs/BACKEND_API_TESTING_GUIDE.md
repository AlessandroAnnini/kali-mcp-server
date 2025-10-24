# Backend API Security Testing Guide

Comprehensive guide for testing Node.js, C#/.NET, and other backend servers using the Kali MCP Server.

---

## Table of Contents

- [Overview](#overview)
- [Node.js / Express Testing](#nodejs--express-testing)
- [C# / .NET / ASP.NET Core Testing](#c--net--aspnet-core-testing)
- [API Security Testing](#api-security-testing)
- [Database Security](#database-security)
- [Authentication & Authorization](#authentication--authorization)
- [Common Backend Vulnerabilities](#common-backend-vulnerabilities)
- [Testing Workflows](#testing-workflows)
- [Framework-Specific Issues](#framework-specific-issues)

---

## Overview

### What Makes Backend Testing Different?

Backend servers have unique security concerns:

- **Direct database access** - SQL injection is more critical
- **Authentication logic** - JWT, sessions, OAuth
- **API endpoints** - RESTful, GraphQL, gRPC
- **Business logic** - Authorization, data validation
- **Server configuration** - CORS, headers, SSL/TLS

### Tools Available for Backend Testing

All tools work with backend servers:

| Tool                       | Node.js | C#/.NET | Use Case                              |
| -------------------------- | ------- | ------- | ------------------------------------- |
| **sqlmap_scan**            | ✅      | ✅      | SQL injection (critical for backends) |
| **zap_scan**               | ✅      | ✅      | API vulnerability scanning            |
| **nuclei_scan**            | ✅      | ✅      | CVE detection, exposed endpoints      |
| **security_headers_check** | ✅      | ✅      | HTTP security headers                 |
| **jwt_decode**             | ✅      | ✅      | JWT analysis                          |
| **jwt_security_test**      | ✅      | ✅      | JWT vulnerabilities                   |
| **testssl_scan**           | ✅      | ✅      | SSL/TLS configuration                 |
| **nmap_scan**              | ✅      | ✅      | Port scanning, service detection      |

---

## Node.js / Express Testing

### Common Security Issues

1. **SQL Injection** - Raw queries, ORM misuse
2. **NoSQL Injection** - MongoDB query injection
3. **JWT Vulnerabilities** - Weak secrets, no expiration
4. **Prototype Pollution** - Object manipulation
5. **Command Injection** - `child_process` misuse
6. **Path Traversal** - File system access
7. **Insecure Dependencies** - npm packages with CVEs
8. **Server-Side Request Forgery (SSRF)** - Unvalidated URLs

### Testing Workflow for Node.js APIs

#### 1. Quick Health Check (5 minutes)

```javascript
const apiUrl = 'http://localhost:3000';

// Check security headers
security_headers_check({
  target: apiUrl,
});

// Scan for exposed endpoints
nuclei_scan({
  target: apiUrl,
  templates: 'exposures',
  severity: 'critical,high',
});
```

#### 2. Authentication Testing (15 minutes)

```javascript
const apiUrl = 'http://localhost:3000/api';

// Test login endpoint for SQL injection
sqlmap_scan({
  target: `${apiUrl}/auth/login`,
  data: 'email=test@example.com&password=password123',
  level: 3,
  risk: 2,
});

// Test JWT security
jwt_security_test({
  token: 'your-jwt-token-here',
  endpoint: `${apiUrl}/users/me`,
});

// Decode and analyze JWT
jwt_decode({
  token: 'your-jwt-token-here',
  verify: true,
});
```

#### 3. API Endpoint Testing (30 minutes)

```javascript
const apiUrl = 'http://localhost:3000/api';

// Test all GET endpoints
sqlmap_scan({
  target: `${apiUrl}/users?id=1`,
  level: 3,
  risk: 2,
});

sqlmap_scan({
  target: `${apiUrl}/products?category=electronics&sort=price`,
  level: 2,
});

// Test POST endpoints
sqlmap_scan({
  target: `${apiUrl}/users`,
  data: 'name=John&email=john@example.com&role=admin',
  level: 3,
  risk: 2,
});

// Test PUT/PATCH endpoints
sqlmap_scan({
  target: `${apiUrl}/users/123`,
  data: 'name=Updated Name&email=new@example.com',
  level: 2,
});

// Comprehensive API scan
zap_scan({
  target: apiUrl,
  scan_type: 'api',
});
```

#### 4. Database Security (20 minutes)

```javascript
// Test for SQL injection in search
sqlmap_scan({
  target: 'http://localhost:3000/api/search?q=test',
  level: 4,
  risk: 3,
});

// Test for NoSQL injection (MongoDB)
sqlmap_scan({
  target: 'http://localhost:3000/api/users',
  data: 'username[$ne]=null&password[$ne]=null',
  level: 3,
  risk: 2,
});
```

### Node.js Specific Vulnerabilities

#### SQL Injection in Node.js

**Vulnerable Code:**

```javascript
// BAD - String concatenation
app.get('/users/:id', async (req, res) => {
  const query = `SELECT * FROM users WHERE id = ${req.params.id}`;
  const user = await db.query(query);
  res.json(user);
});
```

**Test with:**

```javascript
sqlmap_scan({
  target: 'http://localhost:3000/users/1',
  level: 3,
  risk: 2,
});
```

**Secure Code:**

```javascript
// GOOD - Parameterized query
app.get('/users/:id', async (req, res) => {
  const query = 'SELECT * FROM users WHERE id = ?';
  const user = await db.query(query, [req.params.id]);
  res.json(user);
});

// Or use ORM
const user = await User.findByPk(req.params.id);
```

#### NoSQL Injection (MongoDB)

**Vulnerable Code:**

```javascript
// BAD
app.post('/login', async (req, res) => {
  const user = await User.findOne({
    username: req.body.username,
    password: req.body.password,
  });
});
```

**Test with:**

```javascript
sqlmap_scan({
  target: 'http://localhost:3000/login',
  data: 'username[$ne]=&password[$ne]=',
  level: 3,
});
```

**Secure Code:**

```javascript
// GOOD - Validate and sanitize
const { username, password } = req.body;
if (typeof username !== 'string' || typeof password !== 'string') {
  return res.status(400).send('Invalid input');
}
const user = await User.findOne({ username, password: hash(password) });
```

#### JWT Vulnerabilities

**Vulnerable Code:**

```javascript
// BAD - Weak secret
const token = jwt.sign({ userId: user.id }, 'secret', { expiresIn: '30d' });

// BAD - No verification
app.get('/admin', (req, res) => {
  const decoded = jwt.decode(req.headers.authorization);
  if (decoded.role === 'admin') {
    // Allow access
  }
});
```

**Test with:**

```javascript
jwt_security_test({
  token: 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...',
  endpoint: 'http://localhost:3000/admin',
});

jwt_decode({
  token: 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...',
  verify: true,
  secret: 'secret',
});
```

**Secure Code:**

```javascript
// GOOD - Strong secret, verification
const token = jwt.sign(
  { userId: user.id, role: user.role },
  process.env.JWT_SECRET, // Strong, random secret
  { expiresIn: '1h' }
);

// GOOD - Always verify
const authMiddleware = (req, res, next) => {
  try {
    const token = req.headers.authorization?.split(' ')[1];
    const decoded = jwt.verify(token, process.env.JWT_SECRET);
    req.user = decoded;
    next();
  } catch (err) {
    res.status(401).send('Invalid token');
  }
};
```

#### Command Injection

**Vulnerable Code:**

```javascript
// BAD
const { exec } = require('child_process');
app.get('/ping', (req, res) => {
  exec(`ping -c 4 ${req.query.host}`, (error, stdout) => {
    res.send(stdout);
  });
});
```

**Test with:**

```javascript
// Manual test: http://localhost:3000/ping?host=google.com; cat /etc/passwd
nuclei_scan({
  target: 'http://localhost:3000',
  templates: 'cves,injection',
  severity: 'critical,high',
});
```

**Secure Code:**

```javascript
// GOOD - Validate input
const dns = require('dns').promises;
app.get('/ping', async (req, res) => {
  const host = req.query.host;
  // Validate hostname format
  if (!/^[a-zA-Z0-9.-]+$/.test(host)) {
    return res.status(400).send('Invalid host');
  }
  // Use safe API instead of exec
  try {
    const addresses = await dns.resolve4(host);
    res.json({ host, addresses });
  } catch (err) {
    res.status(500).send('DNS lookup failed');
  }
});
```

### Express-Specific Security

**Security Headers with Helmet:**

```javascript
const helmet = require('helmet');
app.use(helmet());

// Custom CSP
app.use(
  helmet.contentSecurityPolicy({
    directives: {
      defaultSrc: ["'self'"],
      styleSrc: ["'self'", "'unsafe-inline'"],
    },
  })
);
```

**Test with:**

```javascript
security_headers_check({
  target: 'http://localhost:3000',
});
```

**Rate Limiting:**

```javascript
const rateLimit = require('express-rate-limit');
const limiter = rateLimit({
  windowMs: 15 * 60 * 1000, // 15 minutes
  max: 100, // Limit each IP to 100 requests per windowMs
});

app.use('/api/', limiter);
```

**CORS Configuration:**

```javascript
const cors = require('cors');
app.use(
  cors({
    origin: ['https://myapp.com'],
    credentials: true,
  })
);
```

**Test with:**

```javascript
nuclei_scan({
  target: 'http://localhost:3000',
  templates: 'misconfigurations',
});
```

---

## C# / .NET / ASP.NET Core Testing

### Common Security Issues

1. **SQL Injection** - String concatenation in queries
2. **Mass Assignment** - Over-posting vulnerabilities
3. **Insecure Deserialization** - XML/JSON deserialization attacks
4. **XXE (XML External Entity)** - XML parsing vulnerabilities
5. **Open Redirects** - Unvalidated redirect URLs
6. **Weak Authentication** - Cookie security, session management
7. **Missing Authorization** - Controller action security
8. **Insecure Direct Object References** - Predictable IDs

### Testing Workflow for .NET APIs

#### 1. Quick Security Check (5 minutes)

```javascript
const apiUrl = 'http://localhost:5000';

// Check security headers
security_headers_check({
  target: apiUrl,
});

// Check for exposed endpoints
nuclei_scan({
  target: apiUrl,
  templates: 'exposures,misconfigurations',
  severity: 'high,critical',
});
```

#### 2. Authentication Testing (15 minutes)

```javascript
const apiUrl = 'http://localhost:5000/api';

// Test login for SQL injection
sqlmap_scan({
  target: `${apiUrl}/auth/login`,
  data: 'username=admin&password=password',
  level: 3,
  risk: 2,
});

// Test JWT security (ASP.NET Core uses JWT)
jwt_security_test({
  token: 'your-bearer-token',
  endpoint: `${apiUrl}/users/me`,
});

// Test cookie security if using cookie auth
security_headers_check({
  target: `${apiUrl}/account/login`,
});
```

#### 3. API Endpoint Testing (30 minutes)

```javascript
const apiUrl = 'http://localhost:5000/api';

// Test Entity Framework queries
sqlmap_scan({
  target: `${apiUrl}/products?id=1`,
  level: 3,
  risk: 2,
});

// Test for mass assignment
sqlmap_scan({
  target: `${apiUrl}/users`,
  data: 'Name=John&Email=john@example.com&IsAdmin=true',
  level: 2,
});

// Comprehensive API scan
zap_scan({
  target: apiUrl,
  scan_type: 'api',
});
```

#### 4. SSL/TLS Testing (Kestrel/IIS)

```javascript
// Test HTTPS configuration
testssl_scan({
  target: 'https://localhost:5001',
});
```

### C# / .NET Specific Vulnerabilities

#### SQL Injection in Entity Framework

**Vulnerable Code:**

```csharp
// BAD - String interpolation
[HttpGet("{id}")]
public IActionResult GetUser(int id)
{
    var user = _context.Users
        .FromSqlRaw($"SELECT * FROM Users WHERE Id = {id}")
        .FirstOrDefault();
    return Ok(user);
}
```

**Test with:**

```javascript
sqlmap_scan({
  target: 'http://localhost:5000/api/users/1',
  level: 3,
  risk: 2,
});
```

**Secure Code:**

```csharp
// GOOD - Parameterized query
[HttpGet("{id}")]
public IActionResult GetUser(int id)
{
    var user = _context.Users
        .FromSqlRaw("SELECT * FROM Users WHERE Id = {0}", id)
        .FirstOrDefault();
    return Ok(user);
}

// BETTER - Use LINQ
var user = _context.Users.Find(id);
```

#### Mass Assignment / Over-Posting

**Vulnerable Code:**

```csharp
// BAD - Binding to domain model
[HttpPost]
public IActionResult CreateUser([FromBody] User user)
{
    _context.Users.Add(user);
    _context.SaveChanges();
    return Ok(user);
}
// Attacker can send: { "Name": "John", "IsAdmin": true }
```

**Test with:**

```javascript
sqlmap_scan({
  target: 'http://localhost:5000/api/users',
  data: 'Name=Hacker&Email=hack@evil.com&IsAdmin=true&Role=Admin',
  level: 2,
});
```

**Secure Code:**

```csharp
// GOOD - Use DTO with only allowed fields
public class CreateUserDto
{
    public string Name { get; set; }
    public string Email { get; set; }
    // IsAdmin is NOT in DTO
}

[HttpPost]
public IActionResult CreateUser([FromBody] CreateUserDto dto)
{
    var user = new User
    {
        Name = dto.Name,
        Email = dto.Email,
        IsAdmin = false // Set explicitly
    };
    _context.Users.Add(user);
    _context.SaveChanges();
    return Ok(user);
}
```

#### Insecure Deserialization

**Vulnerable Code:**

```csharp
// BAD - Deserializing untrusted data
[HttpPost]
public IActionResult Process([FromBody] string data)
{
    var formatter = new BinaryFormatter();
    var stream = new MemoryStream(Convert.FromBase64String(data));
    var obj = formatter.Deserialize(stream); // DANGEROUS!
    return Ok(obj);
}
```

**Test with:**

```javascript
nuclei_scan({
  target: 'http://localhost:5000',
  templates: 'cves,deserialization',
  severity: 'critical,high',
});
```

**Secure Code:**

```csharp
// GOOD - Use safe serializers with type validation
[HttpPost]
public IActionResult Process([FromBody] MyDto data)
{
    // Use System.Text.Json (safe by default in .NET Core)
    return Ok(data);
}
```

#### Authorization Bypass

**Vulnerable Code:**

```csharp
// BAD - Checking user claims in controller
[HttpGet("{id}")]
public IActionResult GetDocument(int id)
{
    var doc = _context.Documents.Find(id);
    if (User.Claims.First(c => c.Type == "role").Value == "admin")
    {
        return Ok(doc); // Only checks role, not ownership
    }
    return Forbid();
}
```

**Test with:**

```javascript
// Test with different user tokens
jwt_security_test({
  token: 'low-privilege-user-token',
  endpoint: 'http://localhost:5000/api/documents/123',
});

sqlmap_scan({
  target: 'http://localhost:5000/api/documents/1',
  level: 2,
});
```

**Secure Code:**

```csharp
// GOOD - Resource-based authorization
[HttpGet("{id}")]
public async Task<IActionResult> GetDocument(int id)
{
    var doc = await _context.Documents.FindAsync(id);
    if (doc == null) return NotFound();

    var authResult = await _authorizationService
        .AuthorizeAsync(User, doc, "DocumentPolicy");

    if (!authResult.Succeeded)
        return Forbid();

    return Ok(doc);
}
```

### ASP.NET Core Security Best Practices

**Security Headers:**

```csharp
// Startup.cs or Program.cs
app.Use(async (context, next) =>
{
    context.Response.Headers.Add("X-Frame-Options", "DENY");
    context.Response.Headers.Add("X-Content-Type-Options", "nosniff");
    context.Response.Headers.Add("X-XSS-Protection", "1; mode=block");
    context.Response.Headers.Add(
        "Content-Security-Policy",
        "default-src 'self'"
    );
    await next();
});
```

**Test with:**

```javascript
security_headers_check({
  target: 'http://localhost:5000',
});
```

**CORS Configuration:**

```csharp
builder.Services.AddCors(options =>
{
    options.AddPolicy("Production", policy =>
    {
        policy.WithOrigins("https://myapp.com")
              .AllowCredentials()
              .AllowAnyMethod()
              .AllowAnyHeader();
    });
});

app.UseCors("Production");
```

**JWT Configuration:**

```csharp
builder.Services.AddAuthentication(JwtBearerDefaults.AuthenticationScheme)
    .AddJwtBearer(options =>
    {
        options.TokenValidationParameters = new TokenValidationParameters
        {
            ValidateIssuer = true,
            ValidateAudience = true,
            ValidateLifetime = true,
            ValidateIssuerSigningKey = true,
            ValidIssuer = Configuration["Jwt:Issuer"],
            ValidAudience = Configuration["Jwt:Audience"],
            IssuerSigningKey = new SymmetricSecurityKey(
                Encoding.UTF8.GetBytes(Configuration["Jwt:Key"])
            )
        };
    });
```

**Test with:**

```javascript
jwt_security_test({
  token: 'your-aspnet-jwt-token',
  endpoint: 'http://localhost:5000/api/protected',
});
```

---

## API Security Testing

### REST API Testing

```javascript
const apiUrl = 'http://localhost:3000/api';

// Test GET endpoints
sqlmap_scan({
  target: `${apiUrl}/users?role=admin`,
  level: 2,
});

// Test POST endpoints
sqlmap_scan({
  target: `${apiUrl}/users`,
  data: 'name=Test&email=test@example.com',
  level: 3,
  risk: 2,
});

// Test PUT endpoints
sqlmap_scan({
  target: `${apiUrl}/users/123`,
  data: 'name=Updated',
  level: 2,
});

// Test DELETE endpoints
sqlmap_scan({
  target: `${apiUrl}/users/123`,
  level: 1,
});

// Comprehensive API scan
zap_scan({
  target: apiUrl,
  scan_type: 'api',
});
```

### GraphQL API Testing

**Testing GraphQL Endpoints:**

```javascript
// Test for injection in GraphQL queries
sqlmap_scan({
  target: 'http://localhost:4000/graphql',
  data: 'query={users(id:"1"){name,email}}',
  level: 3,
  risk: 2,
});

// Use nuclei for GraphQL-specific issues
nuclei_scan({
  target: 'http://localhost:4000/graphql',
  templates: 'cves,exposures',
});
```

**Common GraphQL Issues:**

- Introspection enabled in production
- No query depth limiting
- No query complexity limiting
- Mass data exposure

---

## Database Security

### Testing Different Databases

#### PostgreSQL (Common with Node.js)

```javascript
sqlmap_scan({
  target: 'http://localhost:3000/api/users?id=1',
  level: 3,
  risk: 2,
  // SQLMap will detect PostgreSQL
});
```

#### SQL Server (Common with C#/.NET)

```javascript
sqlmap_scan({
  target: 'http://localhost:5000/api/products?category=electronics',
  level: 3,
  risk: 2,
  // SQLMap will detect MSSQL
});
```

#### MongoDB (NoSQL - Node.js)

```javascript
// Test for NoSQL injection
sqlmap_scan({
  target: 'http://localhost:3000/api/search',
  data: 'query[$regex]=.*&query[$options]=i',
  level: 3,
});
```

#### MySQL (Both Node.js and C#)

```javascript
sqlmap_scan({
  target: 'http://localhost:3000/api/articles?id=1',
  level: 4,
  risk: 3,
});
```

---

## Authentication & Authorization

### Testing Authentication Endpoints

```javascript
const authUrl = 'http://localhost:3000/auth';

// Test login
sqlmap_scan({
  target: `${authUrl}/login`,
  data: 'username=admin&password=password',
  level: 3,
  risk: 2,
});

// Test registration
sqlmap_scan({
  target: `${authUrl}/register`,
  data: 'username=newuser&password=pass123&email=test@test.com',
  level: 2,
});

// Test password reset
sqlmap_scan({
  target: `${authUrl}/reset-password`,
  data: 'email=user@example.com',
  level: 2,
});

// Test JWT endpoints
jwt_security_test({
  token: 'your-jwt-token',
  endpoint: `${authUrl}/verify`,
});
```

### Testing Authorization

```javascript
// Test IDOR (Insecure Direct Object Reference)
sqlmap_scan({
  target: 'http://localhost:3000/api/users/1/documents',
  level: 2,
});

// Try accessing other users' resources
sqlmap_scan({
  target: 'http://localhost:3000/api/users/2/documents',
  level: 2,
});

// Test privilege escalation
sqlmap_scan({
  target: 'http://localhost:3000/api/admin/users',
  level: 2,
});
```

---

## Common Backend Vulnerabilities

### 1. API Key Exposure

**Test for:**

```javascript
nuclei_scan({
  target: 'http://localhost:3000',
  templates: 'tokens,exposures',
  severity: 'critical,high',
});
```

**Check for:**

- API keys in error messages
- Keys in configuration endpoints
- Keys in version control
- Keys in environment variables accessible via API

### 2. Sensitive Data Exposure

**Test with:**

```javascript
zap_scan({
  target: 'http://localhost:3000',
  scan_type: 'baseline',
});

nuclei_scan({
  target: 'http://localhost:3000',
  templates: 'exposures',
});
```

**Look for:**

- `/api/config` exposing secrets
- Stack traces with sensitive info
- Database connection strings
- Unencrypted data transmission

### 3. Broken Access Control

**Test all endpoints with different privilege levels:**

```javascript
// As admin
jwt_decode({
  token: 'admin-jwt-token',
});

// As regular user
jwt_decode({
  token: 'user-jwt-token',
});

// Test each endpoint with both tokens
sqlmap_scan({
  target: 'http://localhost:3000/api/admin/settings',
  level: 2,
});
```

### 4. Security Misconfiguration

**Test for:**

```javascript
security_headers_check({
  target: 'http://localhost:3000',
});

nuclei_scan({
  target: 'http://localhost:3000',
  templates: 'misconfigurations',
  severity: 'medium,high,critical',
});
```

**Common misconfigurations:**

- Debug mode enabled
- Default credentials
- Verbose error messages
- Unnecessary services running
- Directory listing enabled

---

## Testing Workflows

### Daily Quick Check (5 minutes)

```javascript
const apiUrl = 'http://localhost:3000';

// Security headers
security_headers_check({ target: apiUrl });

// Exposed endpoints
nuclei_scan({
  target: apiUrl,
  templates: 'exposures',
  severity: 'critical,high',
});
```

### Pre-Commit Testing (20 minutes)

```javascript
const apiUrl = 'http://localhost:3000/api';

// Headers
security_headers_check({ target: apiUrl });

// New endpoint SQL injection test
sqlmap_scan({
  target: `${apiUrl}/your-new-endpoint`,
  level: 2,
  risk: 1,
});

// JWT if changed
jwt_security_test({
  token: 'current-token',
  endpoint: `${apiUrl}/protected`,
});
```

### Weekly Deep Scan (60 minutes)

```javascript
const apiUrl = 'http://localhost:3000';

// 1. Security posture
security_headers_check({ target: apiUrl });

// 2. All endpoints
sqlmap_scan({
  target: `${apiUrl}/api/users?id=1`,
  level: 3,
  risk: 2,
});

sqlmap_scan({
  target: `${apiUrl}/api/products?category=all`,
  level: 3,
  risk: 2,
});

// 3. Authentication
jwt_security_test({
  token: 'test-token',
  endpoint: `${apiUrl}/api/protected`,
});

// 4. Comprehensive scan
zap_scan({
  target: apiUrl,
  scan_type: 'full',
});

// 5. CVE detection
nuclei_scan({
  target: apiUrl,
  templates: 'cves,exposures,misconfigurations',
  severity: 'critical,high,medium',
});

// 6. SSL/TLS
testssl_scan({
  target: 'https://localhost:5001',
});
```

### Pre-Production Testing (120 minutes)

```javascript
// Use VPN for anonymity
vpn_connect({ server: 'se got' });
vpn_status({ verbose: true });

const apiUrl = 'http://localhost:3000';

// Aggressive testing on all endpoints
// Run all weekly tests with higher levels
sqlmap_scan({
  target: `${apiUrl}/api/users?id=1`,
  level: 5,
  risk: 3,
});

// Port scanning
nmap_scan({
  target: 'localhost',
  scan_type: 'full',
  ports: '1-65535',
});

// Disconnect VPN
vpn_disconnect();
```

---

## Framework-Specific Issues

### Express.js

**Common Issues:**

- Missing helmet middleware
- No rate limiting
- CORS misconfiguration
- Session management issues
- Exposed stack traces

**Quick Fix Checklist:**

```javascript
// Install security packages
npm install helmet express-rate-limit cors

// Apply middleware
const helmet = require('helmet');
const rateLimit = require('express-rate-limit');
const cors = require('cors');

app.use(helmet());
app.use(rateLimit({ windowMs: 15 * 60 * 1000, max: 100 }));
app.use(cors({ origin: 'https://yourdomain.com' }));
```

### Fastify (Node.js)

**Security plugins:**

```javascript
const fastify = require('fastify')();
await fastify.register(require('@fastify/helmet'));
await fastify.register(require('@fastify/cors'), {
  origin: 'https://yourdomain.com',
});
await fastify.register(require('@fastify/rate-limit'), {
  max: 100,
  timeWindow: '15 minutes',
});
```

### NestJS

**Built-in security:**

```typescript
// main.ts
import helmet from 'helmet';
import * as csurf from 'csurf';

app.use(helmet());
app.use(csurf());
app.enableCors({
  origin: 'https://yourdomain.com',
  credentials: true,
});
```

### ASP.NET Core

**Security configuration:**

```csharp
// Program.cs
builder.Services.AddHsts(options =>
{
    options.MaxAge = TimeSpan.FromDays(365);
    options.IncludeSubDomains = true;
});

builder.Services.AddHttpsRedirection(options =>
{
    options.RedirectStatusCode = StatusCodes.Status307TemporaryRedirect;
    options.HttpsPort = 5001;
});

app.UseHsts();
app.UseHttpsRedirection();
```

---

## Quick Reference

### Node.js API Testing Checklist

```javascript
// ✅ Security headers
security_headers_check({ target: 'http://localhost:3000' });

// ✅ SQL injection (all endpoints)
sqlmap_scan({
  target: 'http://localhost:3000/api/endpoint',
  level: 3,
  risk: 2,
});

// ✅ JWT security
jwt_security_test({
  token: 'your-token',
  endpoint: 'http://localhost:3000/api/protected',
});

// ✅ API vulnerabilities
zap_scan({
  target: 'http://localhost:3000/api',
  scan_type: 'api',
});

// ✅ CVE detection
nuclei_scan({
  target: 'http://localhost:3000',
  templates: 'cves,exposures',
});
```

### C#/.NET API Testing Checklist

```javascript
// ✅ Security headers
security_headers_check({ target: 'http://localhost:5000' });

// ✅ SQL injection (Entity Framework)
sqlmap_scan({
  target: 'http://localhost:5000/api/endpoint',
  level: 3,
  risk: 2,
});

// ✅ Mass assignment
sqlmap_scan({
  target: 'http://localhost:5000/api/users',
  data: 'Name=Test&IsAdmin=true',
  level: 2,
});

// ✅ JWT/Bearer token security
jwt_security_test({
  token: 'bearer-token',
  endpoint: 'http://localhost:5000/api/protected',
});

// ✅ SSL/TLS (Kestrel)
testssl_scan({
  target: 'https://localhost:5001',
});

// ✅ API vulnerabilities
zap_scan({
  target: 'http://localhost:5000/api',
  scan_type: 'api',
});
```

---

## Comparison: Node.js vs C#/.NET

| Aspect               | Node.js                           | C#/.NET               |
| -------------------- | --------------------------------- | --------------------- |
| **Primary Risk**     | NoSQL injection                   | Mass assignment       |
| **Auth Standard**    | JWT (custom)                      | JWT (built-in)        |
| **ORM**              | Sequelize, Mongoose               | Entity Framework      |
| **Main Weakness**    | Dependency management             | Deserialization       |
| **Testing Focus**    | npm packages, prototype pollution | Strong typing bypass  |
| **Default Security** | Minimal (Express)                 | Better (ASP.NET Core) |

---

## Additional Resources

### Node.js Security

- [Node.js Security Best Practices](https://nodejs.org/en/docs/guides/security/)
- [OWASP Node.js Security Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Nodejs_Security_Cheat_Sheet.html)
- npm audit documentation

### .NET Security

- [ASP.NET Core Security](https://docs.microsoft.com/en-us/aspnet/core/security/)
- [OWASP .NET Security Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/DotNet_Security_Cheat_Sheet.html)
- Entity Framework Security

---

**Remember:** Backend security is critical because backends have direct database access and contain business logic. Always test thoroughly before deployment!

**Version:** 1.0
**Last Updated:** October 2024
