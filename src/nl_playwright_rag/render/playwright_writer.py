from __future__ import annotations

from pathlib import Path, PurePosixPath
from typing import Any

from ..utils.fs import camel_name, ensure_dir, safe_name
from .inspector_writer import write_inspector_workflow
from .integration_writer import write_integration_support


def write_base_project(output_dir: str | Path) -> None:
    out = ensure_dir(output_dir)
    (out / "package.json").write_text(package_json(), encoding="utf-8")
    (out / "tsconfig.json").write_text(tsconfig_json(), encoding="utf-8")
    (out / "playwright.config.ts").write_text(playwright_config(), encoding="utf-8")
    (out / ".env.example").write_text(env_example(), encoding="utf-8")
    (out / ".gitignore").write_text(generated_gitignore(), encoding="utf-8")
    ensure_dir(out / "src" / "pages")
    ensure_dir(out / "src" / "fixtures")
    ensure_dir(out / "src" / "support")
    ensure_dir(out / "src" / "support" / "api")
    ensure_dir(out / "src" / "support" / "db")
    ensure_dir(out / "tests")
    ensure_dir(out / "tools")
    ensure_dir(out / "auth")
    ensure_dir(out / "locator-catalog")
    ensure_dir(out / "functional_testcases")
    ensure_dir(out / "source-map")
    write_semantic_actions(out / "src" / "support" / "semanticActions.ts")
    write_integration_support(out)
    write_inspector_workflow(out)



def env_example() -> str:
    return """
# Application under test
BASE_URL=https://example.com
TEST_ID_ATTRIBUTE=data-testid
AUTH_STORAGE_STATE=auth/storage-state.json
CRAWLER_MAX_PAGES=25
CRAWLER_MAX_DEPTH=3

# API integration. Keep real tokens in local .env or CI secrets only.
API_ENABLED=false
API_BASE_URL=https://example.com/api
API_HEALTH_PATH=/health
API_BEARER_TOKEN=
API_CORRELATION_ID=

# DB integration. Supported out of the box: postgres, mysql/mariadb.
DB_ENABLED=false
DB_VENDOR=postgres
DB_CONNECTION_STRING=
DB_HOST=localhost
DB_PORT=5432
DB_NAME=appdb
DB_USER=app_user
DB_PASSWORD=
DB_POOL_MAX=5
DB_SSL=false
DB_SSL_REJECT_UNAUTHORIZED=true
""".lstrip()


def generated_gitignore() -> str:
    return """
node_modules/
playwright-report/
test-results/
.env
auth/*.json
*.log
""".lstrip()

def package_json() -> str:
    return """
{
  "name": "generated-playwright-from-nl",
  "version": "1.0.0",
  "private": true,
  "scripts": {
    "test": "playwright test",
    "test:headed": "playwright test --headed",
    "ui": "playwright test --ui",
    "typecheck": "tsc -p tsconfig.json --noEmit",
    "check:fixtures": "tsx tools/validate-playwright-project.ts",
    "check:playwright": "playwright test --list",
    "check:all": "npm run check:fixtures && npm run typecheck && npm run check:playwright",
    "doctor:integration": "tsx tools/db-api-doctor.ts",
    "db:ping": "DB_ENABLED=true tsx tools/db-api-doctor.ts",
    "api:health": "API_ENABLED=true tsx tools/db-api-doctor.ts",
    "codegen": "playwright codegen",
    "inspector:locators": "tsx tools/locator-inspector.ts",
    "inspector:apply": "tsx tools/apply-locator-catalog.ts",
    "inspector:validate": "tsx tools/validate-locator-catalog.ts",
    "auth:bootstrap": "tsx tools/auth-bootstrap.ts",
    "crawl:auth": "tsx tools/authenticated-crawler.ts",
    "crawl:apply": "npm run crawl:auth && npm run inspector:apply && npm run check:all"
  },
  "devDependencies": {
    "@playwright/test": "^1.52.0",
    "@types/node": "^22.0.0",
    "@types/pg": "^8.11.10",
    "typescript": "^5.5.0",
    "tsx": "^4.19.0"
  },
  "dependencies": {
    "dotenv": "^16.4.5",
    "mysql2": "^3.11.0",
    "pg": "^8.13.0",
    "yaml": "^2.4.5"
  }
}
""".lstrip()


def tsconfig_json() -> str:
    return """
{
  "compilerOptions": {
    "target": "ES2022",
    "module": "CommonJS",
    "moduleResolution": "Node",
    "strict": true,
    "esModuleInterop": true,
    "skipLibCheck": true,
    "forceConsistentCasingInFileNames": true,
    "resolveJsonModule": true,
    "types": ["node", "@playwright/test"]
  },
  "include": ["src/**/*.ts", "tests/**/*.ts", "tools/**/*.ts", "playwright.config.ts"]
}
""".lstrip()


def playwright_config() -> str:
    return """
import { defineConfig, devices } from '@playwright/test';
import dotenv from 'dotenv';

dotenv.config();

export default defineConfig({
  testDir: './tests',
  timeout: 60_000,
  expect: { timeout: 10_000 },
  fullyParallel: false,
  reporter: [['html'], ['list']],
  use: {
    baseURL: process.env.BASE_URL || 'http://localhost:3000',
    testIdAttribute: process.env.TEST_ID_ATTRIBUTE || 'data-testid',
    trace: 'retain-on-failure',
    screenshot: 'only-on-failure',
    video: 'retain-on-failure'
  },
  projects: [
    { name: 'chromium', use: { ...devices['Desktop Chrome'] } }
  ]
});
""".lstrip()


def write_semantic_actions(path: Path) -> None:
    path.write_text("""
import { expect, Locator, Page } from '@playwright/test';

export type DataRecord = Record<string, unknown>;

export async function firstVisible(candidates: Locator[], description: string): Promise<Locator> {
  const errors: string[] = [];
  for (const candidate of candidates) {
    try {
      const first = candidate.first();
      if (await first.isVisible({ timeout: 1500 })) {
        return first;
      }
    } catch (error) {
      errors.push(String(error));
    }
  }
  throw new Error(`Unable to find visible element for ${description}. Candidate errors: ${errors.slice(0, 3).join(' | ')}`);
}

export function wordsToTestId(text: string): string {
  return text.trim().toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
}

export async function clickByName(page: Page, name: string): Promise<void> {
  const pattern = new RegExp(escapeRegExp(name), 'i');
  const locator = await firstVisible([
    page.getByRole('button', { name: pattern }),
    page.getByRole('link', { name: pattern }),
    page.getByTestId(wordsToTestId(name)),
    page.getByText(pattern),
    page.locator(`[aria-label*=\"${cssEscape(name)}\" i]`),
  ], `click target \"${name}\"`);
  await locator.click();
}

export async function fillByName(page: Page, name: string, value: string): Promise<void> {
  const pattern = new RegExp(escapeRegExp(name), 'i');
  const locator = await firstVisible([
    page.getByLabel(pattern),
    page.getByPlaceholder(pattern),
    page.getByTestId(wordsToTestId(name)),
    page.locator(`input[name*=\"${cssEscape(name)}\" i]`),
    page.locator(`textarea[name*=\"${cssEscape(name)}\" i]`),
  ], `input field \"${name}\"`);
  await locator.fill(value);
}

export async function expectTextVisible(page: Page, text: string): Promise<void> {
  await expect(page.getByText(new RegExp(escapeRegExp(text), 'i')).first()).toBeVisible();
}

export async function expectUrlContains(page: Page, value: string): Promise<void> {
  await expect(page).toHaveURL(new RegExp(escapeRegExp(value), 'i'));
}

export function normalizeRecord(input?: unknown): DataRecord {
  if (!input || typeof input !== 'object' || Array.isArray(input)) return {};
  return input as DataRecord;
}

export function pickText(record: DataRecord, keys: string[], fallback = ''): string {
  for (const key of keys) {
    const value = readPath(record, key);
    if (value !== undefined && value !== null && String(value).length > 0) return String(value);
  }
  return fallback;
}

export function describeAction(methodName: string): string {
  return methodName
    .replace(/[_-]+/g, ' ')
    .replace(/([a-z])([A-Z])/g, '$1 $2')
    .trim();
}

function readPath(record: DataRecord, path: string): unknown {
  return path.split('.').reduce<unknown>((current, part) => {
    if (current && typeof current === 'object' && part in current) {
      return (current as DataRecord)[part];
    }
    return undefined;
  }, record);
}

function escapeRegExp(value: string): string {
  const special = new Set(['.', '*', '+', '?', '^', '$', '{', '}', '(', ')', '|', '[', ']', '\\\\']);
  return value.split('').map((char) => special.has(char) ? `\\\\${char}` : char).join('');
}

function cssEscape(value: string): string {
  return value.replace(/\"/g, '\\\"');
}
""".lstrip(), encoding="utf-8")


def deterministic_page_class_from_contract(page_contract: dict[str, Any]) -> str:
    cls = str(page_contract.get("targetClass") or safe_name(page_contract.get("sourceClass") or "ApplicationPage", "ApplicationPage"))
    if not cls.endswith("Page"):
        cls += "Page"

    source_methods = page_contract.get("sourceMethods", []) or []
    locator_names = [str(l.get("name")) for l in page_contract.get("locators", []) or [] if l.get("name")]
    method_names: list[str] = []
    for method in source_methods:
        name = str(method.get("targetName") or method.get("sourceName") or "performAction")
        if name not in method_names and name != "constructor":
            method_names.append(name)
    if "open" not in method_names:
        method_names.insert(0, "open")
    if "performAction" not in method_names:
        method_names.append("performAction")

    methods = []
    for method_name in method_names:
        methods.append(render_page_method(method_name, locator_names))

    helper_block = render_inspector_helper_block()

    return f"""import {{ Locator, Page }} from '@playwright/test';
import {{ clickByName, describeAction, expectTextVisible, fillByName, normalizeRecord, pickText }} from '../support/semanticActions';

export class {cls} {{
  constructor(private readonly page: Page) {{}}
{''.join(methods)}
{helper_block}
}}
"""


def render_inspector_helper_block() -> str:
    return """
  private inspectedLocator(locatorKey: string): Locator | undefined {
    switch (locatorKey) {
      // INSPECTOR_LOCATORS_START
      // INSPECTOR_LOCATORS_END
      default:
        return undefined;
    }
  }

  private async clickTarget(locatorKey: string, label: string): Promise<void> {
    const locator = this.inspectedLocator(locatorKey);
    if (locator) {
      await locator.click();
      return;
    }
    await clickByName(this.page, label);
  }

  private async fillTarget(locatorKey: string, label: string, value: string): Promise<void> {
    const locator = this.inspectedLocator(locatorKey);
    if (locator) {
      await locator.fill(value);
      return;
    }
    await fillByName(this.page, label, value);
  }

  private async expectTargetVisible(locatorKey: string, label: string, expectedText?: string): Promise<void> {
    const locator = this.inspectedLocator(locatorKey);
    if (locator) {
      await locator.first().waitFor({ state: 'visible' });
      if (expectedText) {
        await expectTextVisible(this.page, expectedText);
      }
      return;
    }
    await expectTextVisible(this.page, expectedText || label);
  }

  // INSPECTOR_GETTERS_START
  // INSPECTOR_GETTERS_END
"""


def render_page_method(method_name: str, locator_names: list[str] | None = None) -> str:
    locator_names = locator_names or []
    lower = method_name.lower()
    label = humanize(method_name)
    primary_key = choose_locator_key(method_name, locator_names, default=method_name)
    if method_name == "open" or any(word in lower for word in ["open", "launch", "navigate", "goto"]):
        return """
  async open(url: string): Promise<void> {
    await this.page.goto(url);
    await this.page.waitForLoadState('domcontentloaded');
  }
"""
    if lower in {"login", "signin", "sign_in", "sign-in"} or lower.startswith("loginwith") or lower.startswith("signinwith"):
        username_key = choose_locator_key("username", locator_names, default="usernameInput")
        password_key = choose_locator_key("password", locator_names, default="passwordInput")
        login_key = choose_locator_key("loginButton", locator_names, default="loginButton")
        return f"""
  async {method_name}(input?: unknown): Promise<void> {{
    const data = normalizeRecord(input);
    const username = pickText(data, ['username', 'userName', 'email', 'login.username', 'login.userName']);
    const password = pickText(data, ['password', 'pwd', 'login.password']);
    if (username) await this.fillTarget('{escape_ts(username_key)}', 'username', username);
    if (password) await this.fillTarget('{escape_ts(password_key)}', 'password', password);
    await this.clickTarget('{escape_ts(login_key)}', 'login');
  }}
"""
    if any(word in lower for word in ["fill", "enter", "type", "input", "set"]):
        data_keys = ["value", method_name, "text", "name", "search"]
        if "password" in lower or "pwd" in lower:
            data_keys = ["password", "pwd"] + data_keys
        elif "user" in lower or "email" in lower or "login" in lower:
            data_keys = ["username", "userName", "email"] + data_keys
        keys_ts = ", ".join(f"'{escape_single(k)}'" for k in data_keys)
        return f"""
  async {method_name}(input?: unknown): Promise<void> {{
    const data = normalizeRecord(input);
    const value = pickText(data, [{keys_ts}]);
    await this.fillTarget('{escape_ts(primary_key)}', '{escape_single(label)}', value);
  }}
"""
    if any(word in lower for word in ["click", "submit", "select", "choose", "add", "remove", "logout", "continue", "next", "save"]):
        return f"""
  async {method_name}(input?: unknown): Promise<void> {{
    const data = normalizeRecord(input);
    const actionName = pickText(data, ['actionName', 'button', 'link'], '{escape_single(label)}');
    await this.clickTarget('{escape_ts(primary_key)}', actionName || '{escape_single(label)}');
  }}
"""
    if any(word in lower for word in ["verify", "assert", "check", "validate", "should", "isdisplayed", "displayed", "title", "message", "count", "error", "success", "get"]):
        return f"""
  async {method_name}(expectedText = '{escape_single(label)}'): Promise<void> {{
    await this.expectTargetVisible('{escape_ts(primary_key)}', '{escape_single(label)}', expectedText);
  }}
"""
    return f"""
  async {method_name}(input?: unknown): Promise<void> {{
    const data = normalizeRecord(input);
    const actionName = pickText(data, ['actionName'], describeAction('{escape_single(method_name)}'));
    await this.page.waitForLoadState('domcontentloaded');
    if (actionName) await this.clickTarget('{escape_ts(primary_key)}', actionName).catch(async () => undefined);
  }}
"""


def choose_locator_key(method_name: str, locator_names: list[str], default: str) -> str:
    if not locator_names:
        return default
    words = set(split_words(method_name))
    if "login" in words:
        words.add("button")
    scored: list[tuple[int, str]] = []
    for name in locator_names:
        locator_words = set(split_words(name))
        score = len(words & locator_words) * 10
        lname = name.lower()
        mname = method_name.lower()
        if lname in mname or mname in lname:
            score += 20
        if any(w in mname for w in ["click", "submit", "add", "save", "login"]) and any(w in lname for w in ["button", "btn", "link"]):
            score += 12
        if any(w in mname for w in ["enter", "fill", "type", "username", "password"]) and any(w in lname for w in ["input", "field", "username", "password"]):
            score += 12
        if any(w in mname for w in ["message", "title", "count", "error", "badge"]) and any(w in lname for w in ["message", "title", "count", "error", "badge"]):
            score += 12
        scored.append((score, name))
    scored.sort(key=lambda item: (-item[0], item[1]))
    return scored[0][1] if scored and scored[0][0] > 0 else default


def split_words(value: str) -> list[str]:
    text = value.replace("_", " ").replace("-", " ")
    text = ''.join((' ' + c if c.isupper() else c) for c in text).strip()
    return [p.lower() for p in text.split() if p and p.lower() not in {"input", "button", "field", "page", "locator", "element"}]


def import_prefix_for_spec(test_contract: dict[str, Any]) -> str:
    rel = str(test_contract.get("targetSpec") or "tests/generated.spec.ts").replace("\\", "/")
    parent = PurePosixPath(rel).parent
    depth = len([p for p in parent.parts if p not in {"."}])
    if depth <= 0:
        return "./src"
    return "/".join([".."] * depth + ["src"])


def deterministic_spec_from_contract(flow: dict[str, Any], test_contract: dict[str, Any], contract: dict[str, Any]) -> str:
    title = flow.get("title") or test_contract.get("targetTestTitle") or flow.get("id") or "Generated functional test"
    src_prefix = import_prefix_for_spec(test_contract)
    page_by_name = {str(p.get("targetClass")): p for p in contract.get("pages", []) or []}
    method_map = {
        str(p.get("targetClass")): {str(m.get("targetName")) for m in p.get("sourceMethods", []) or []} | {"open", "performAction"}
        for p in contract.get("pages", []) or []
    }

    page_names: list[str] = []
    for pf in flow.get("pageFunctions", []) or []:
        page = str(pf.get("page") or pf.get("targetPage") or "")
        if page and page in page_by_name and page not in page_names:
            page_names.append(page)
    for step in flow.get("steps", []) or []:
        page = str(step.get("page") or "")
        if page and page in page_by_name and page not in page_names:
            page_names.append(page)
    if not page_names and contract.get("pages"):
        page_names.append(str(contract["pages"][0].get("targetClass")))

    imports = []
    instances = []
    for page_name in page_names:
        imports.append(f"import {{ {page_name} }} from '{src_prefix}/pages/{page_name}';")
        instances.append(f"    const {camel_name(page_name)} = new {page_name}(page);")

    step_lines = [
        "    const data = getTestData();",
        "    const baseUrl = getBaseUrl();",
        *instances,
        "",
    ]

    add_integration_step_lines(step_lines, flow)

    steps = build_executable_steps(flow, title, page_names)

    for index, step in enumerate(steps, start=1):
        action = clean_runtime_text(str(step.get("action") or f"Step {index}"))
        page_name = select_page_for_step(step, page_names)
        obj = camel_name(page_name) if page_name else ""
        fn = select_function_for_step(step, page_name, method_map, flow)
        expected = clean_runtime_text(str(step.get("expected") or action))
        if not obj:
            call = "await page.waitForLoadState('domcontentloaded');"
        elif fn == "open" or "open" in action.lower() or "launch" in action.lower() or "navigate" in action.lower():
            call = f"await {obj}.open(baseUrl);"
        elif is_assertion_like(fn):
            call = f"await {obj}.{fn}('{escape_ts(expected)}');"
        else:
            call = f"await {obj}.{fn}(data);"
        step_lines.append(f"    await test.step('{escape_ts(action)}', async () => {{ {call} }});")

    mapping_comment = f"source mapping: {escape_ts(str(flow.get('id') or test_contract.get('id') or 'generated'))}"
    fixture_args = fixture_args_for_flow(flow)
    return f"""import {{ test }} from '{src_prefix}/fixtures/testFixtures';
import {{ getBaseUrl, getTestData }} from '{src_prefix}/fixtures/testData';
{chr(10).join(imports)}

test.describe('{escape_ts(str(flow.get('sourceTestClass') or 'Generated Suite'))}', () => {{
  test('{escape_ts(title)}', async ({{ {fixture_args} }}) => {{
    // {mapping_comment}
{chr(10).join(step_lines)}
  }});
}});
"""



def fixture_args_for_flow(flow: dict[str, Any]) -> str:
    args = ["page"]
    for item in flow.get("integrationSteps", []) or []:
        if not isinstance(item, dict):
            continue
        kind = str(item.get("type") or "").lower()
        if kind == "api" and "api" not in args:
            args.append("api")
        if kind in {"db", "database"} and "db" not in args:
            args.append("db")
    return ", ".join(args)


def add_integration_step_lines(step_lines: list[str], flow: dict[str, Any]) -> None:
    for item in flow.get("integrationSteps", []) or []:
        if not isinstance(item, dict):
            continue
        kind = str(item.get("type") or "").lower()
        purpose = clean_runtime_text(str(item.get("purpose") or "Prepare or verify backend state"))
        if kind == "api":
            step_lines.append(f"    await test.step('API: {escape_ts(purpose)}', async () => {{ if (process.env.API_ENABLED === 'true') await api.health(process.env.API_HEALTH_PATH || '/health'); }});")
        elif kind in {"db", "database"}:
            step_lines.append(f"    await test.step('DB: {escape_ts(purpose)}', async () => {{ if (db.isEnabled()) await db.ping(); }});")
    if flow.get("integrationSteps"):
        step_lines.append("")


def build_executable_steps(flow: dict[str, Any], title: str, page_names: list[str]) -> list[dict[str, Any]]:
    page_functions = [pf for pf in (flow.get("pageFunctions", []) or []) if isinstance(pf, dict)]
    if page_functions:
        steps: list[dict[str, Any]] = []
        for index, pf in enumerate(page_functions, start=1):
            page = str(pf.get("page") or pf.get("targetPage") or "")
            function = str(pf.get("function") or pf.get("targetMethod") or "performAction")
            steps.append({
                "action": clean_runtime_text(f"{humanize(function)} on {humanize(page)}"),
                "page": page,
                "function": function,
                "expected": "The expected functional state is available." if is_assertion_like(function) else "The action completes successfully.",
            })
        return steps

    raw_steps = flow.get("steps", []) or []
    if raw_steps:
        return raw_steps
    return [{"action": title, "page": page_names[0] if page_names else "", "function": "performAction", "expected": "Expected result is displayed."}]


def is_assertion_like(function_name: str) -> bool:
    lower = str(function_name).lower()
    return any(w in lower for w in ["verify", "assert", "check", "validate", "should", "displayed", "title", "message", "count", "error", "success", "get"])


def select_page_for_step(step: dict[str, Any], page_names: list[str]) -> str:
    page = str(step.get("page") or "")
    if page in page_names:
        return page
    if page and not page.endswith("Page") and f"{page}Page" in page_names:
        return f"{page}Page"
    return page_names[0] if page_names else ""


def select_function_for_step(step: dict[str, Any], page_name: str, method_map: dict[str, set[str]], flow: dict[str, Any]) -> str:
    raw = str(step.get("function") or "")
    if raw in method_map.get(page_name, set()):
        return raw
    if raw and raw[:1].upper() + raw[1:] in method_map.get(page_name, set()):
        return raw[:1].upper() + raw[1:]
    for pf in flow.get("pageFunctions", []) or []:
        if str(pf.get("page")) == page_name and str(pf.get("function")) in method_map.get(page_name, set()):
            return str(pf.get("function"))
    if "open" in str(step.get("action") or "").lower():
        return "open"
    return "performAction"


# Backward-compatible wrappers used by older code paths.
def deterministic_page_class(page_name: str, functions: list[str]) -> str:
    page_contract = {
        "targetClass": page_name if page_name.endswith("Page") else f"{page_name}Page",
        "sourceMethods": [{"targetName": f} for f in functions],
    }
    return deterministic_page_class_from_contract(page_contract)


def deterministic_spec(flow: dict[str, Any]) -> str:
    page_name = safe_name((flow.get("steps") or [{}])[0].get("page") or "Application", "ApplicationPage")
    if not page_name.endswith("Page"):
        page_name += "Page"
    contract = {"pages": [{"targetClass": page_name, "sourceMethods": [{"targetName": "performAction"}]}]}
    return deterministic_spec_from_contract(flow, {"id": flow.get("id")}, contract)


def clean_runtime_text(value: str) -> str:
    replacements = {
        "Selenium test method": "source test method",
        "Selenium test": "source test",
        "Selenium": "source",
        "TestNG": "test framework",
        "WebDriver": "browser",
        "WebElement": "element",
        "PageFactory": "page object setup",
        "@FindBy": "locator",
    }
    text = str(value)
    for old, new in replacements.items():
        text = text.replace(old, new).replace(old.lower(), new)
    return text


def humanize(name: str) -> str:
    text = name.replace("_", " ").replace("-", " ")
    text = ''.join((' ' + c if c.isupper() else c) for c in text).strip()
    return text or name


def escape_ts(value: str) -> str:
    return str(value).replace("\\", "\\\\").replace("'", "\\'").replace("`", "\\`").replace("${", "\\${")


def escape_single(value: str) -> str:
    return str(value).replace("\\", "\\\\").replace("'", "\\'")
