# Dangerous APIs and safe replacements by language

Use this to spot sinks quickly. Always confirm that untrusted data reaches the call before reporting.

## Contents

1. Python
2. JavaScript and TypeScript (Node)
3. Java and Kotlin
4. Go
5. C# (.NET)
6. Ruby
7. PHP
8. Front end

## 1. Python

| Risky | Safer |
|---|---|
| `cursor.execute(f"... {x}")`, `.raw()`, `text()` with formatting | Parameters: `cursor.execute("... %s", (x,))`, ORM filters, bound `text()` params |
| `subprocess.*(shell=True)`, `os.system` | Argument list without shell, allow-listed commands |
| `pickle.load`, `yaml.load`, `marshal` | `json`, `yaml.safe_load` |
| `requests.get(user_url)` | Allow-list hosts, block private and link-local ranges after DNS resolution, disable redirects |
| `open(os.path.join(base, user))` | Resolve and check the path stays under `base` |
| `jinja2` with `autoescape=False`, `Markup(user)` | Autoescape on, no `Markup` on user data |
| `random` for tokens | `secrets.token_urlsafe` |
| `verify=False` | Default verification, pinned CA bundle if needed |

## 2. JavaScript and TypeScript (Node)

| Risky | Safer |
|---|---|
| String-built SQL, `sequelize.query` with interpolation, `$where` in MongoDB | Placeholders and replacements, query builders, no `$where` |
| `child_process.exec` | `execFile` or `spawn` with an argument array |
| `eval`, `new Function`, `vm.runInContext` on input | Do not evaluate input |
| `res.redirect(req.query.next)` | Allow-list of relative paths |
| `fetch(userUrl)`, `axios(userUrl)` | Host allow-list and private-range block |
| `Object.assign(model, req.body)` | Explicit allowed fields (mass assignment) |
| Lodash `merge` or `set` with user keys | Guard `__proto__`, `constructor`, `prototype` (prototype pollution) |
| `jwt.decode` used for auth, `algorithms` not set | `jwt.verify` with an explicit algorithm list |

## 3. Java and Kotlin

| Risky | Safer |
|---|---|
| `Statement` with concatenation, JPQL string building | `PreparedStatement`, named parameters, Criteria API |
| `ObjectInputStream.readObject`, XStream defaults | Avoid native serialisation; allow-list classes |
| XML parsers with external entities enabled | Disable DTDs and external entities (XXE) |
| `Runtime.exec` with a single string | `ProcessBuilder` with arguments |
| SpEL or OGNL on input | Do not evaluate input expressions |

## 4. Go

| Risky | Safer |
|---|---|
| `fmt.Sprintf` into `db.Query` | Placeholders `db.Query("... $1", x)` |
| `exec.Command("sh", "-c", x)` | `exec.Command(bin, args...)` |
| `text/template` for HTML | `html/template` |
| `filepath.Join(base, user)` alone | Clean, then check prefix; or `os.Root` (Go 1.24+) |
| `InsecureSkipVerify: true` | Default TLS verification |

## 5. C# (.NET)

| Risky | Safer |
|---|---|
| `FromSqlRaw` with interpolation, `SqlCommand` concatenation | `FromSqlInterpolated`, parameters |
| `BinaryFormatter`, `TypeNameHandling.All` | `System.Text.Json`, no type name handling |
| `Html.Raw(user)` | Default Razor encoding |
| `[AllowAnonymous]` on sensitive actions | Policy-based `[Authorize]` |

## 6. Ruby

| Risky | Safer |
|---|---|
| `where("name = '#{x}'")` | `where(name: x)` or placeholders |
| `params.permit!` | Explicit `permit(:field)` |
| `send(params[:method])`, `constantize` on input | Allow-listed dispatch |
| `Marshal.load`, `YAML.load` | `JSON.parse`, `YAML.safe_load` |

## 7. PHP

| Risky | Safer |
|---|---|
| `mysqli_query` with concatenation | PDO prepared statements |
| `include $_GET[...]` | Fixed include map |
| `unserialize` on input | `json_decode` |
| `md5`, `sha1` for passwords | `password_hash`, `password_verify` |

## 8. Front end

- `innerHTML`, `outerHTML`, `document.write`, `dangerouslySetInnerHTML`, `v-html`, `[innerHTML]`: XSS unless sanitised with a maintained sanitiser.
- Tokens in `localStorage`: readable by any XSS; prefer `HttpOnly`, `Secure`, `SameSite` cookies with CSRF protection.
- `postMessage` handlers that skip origin checks.
- Secrets or private API keys bundled into client code.
