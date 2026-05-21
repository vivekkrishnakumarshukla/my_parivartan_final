# Selenium Java POM → Functional Test Steps → Playwright TypeScript RAG Migrator

This project converts a Selenium Java/TestNG Page Object Model project into a clean Playwright TypeScript framework through an English functional-testcase layer.

The conversion path is intentionally **not** direct Java-to-TypeScript translation:

```text
Selenium Java source evidence
        ↓
functional_testcases/<module>/<SourceTestClass_sourceTestMethod>.md
        ↓
Playwright TypeScript generated from functional English
```

This removes Selenium/Java/TestNG implementation flavor from the final Playwright project while preserving traceability and one-to-one coverage.

---

## What this build does

- Scans complex Selenium Java projects recursively.
- Supports layouts such as:

```text
project/
  src/
    pages/
    core/
    ui_base/
    utilities/
  tests/
  config/
  resources/
```

- Detects tests from `@Test`, TestNG imports, `*Test.java`, and adjacent `tests/` folders.
- Detects page classes from folders such as `src/pages`, `pageObjects`, `screens`, `ui_base`, plus `*Page.java`, `BasePage`, element fields, and page methods.
- Builds a strict one-to-one migration contract.
- Generates all natural-language functional test cases as Markdown test-step files under:

```text
workspace/<migration_name>/functional_testcases/<module>/*.md
```

- Copies the same Markdown files into the generated Playwright project:

```text
generated-playwright/functional_testcases/<module>/*.md
```

- Generates Playwright page classes with locators/actions inside page files only:

```text
generated-playwright/src/pages/*.ts
```

- Does **not** generate a `pageObjects` folder.
- Converts YAML data into Playwright-friendly YAML and JSON fixtures.
- Adds Playwright-specific compile validation after project generation.
- Adds an Inspector workflow for manually selected Playwright-native locators.
- Adds an authenticated crawler workflow for secure SSO applications using saved Playwright `storageState`.
- Blocks Selenium/TestNG/WebDriver/Java flavor from generated TypeScript.

---

## Important security note for SSO applications

This framework does **not** bypass, hack, scrape, or inject enterprise credentials.

For secure SSO applications, the supported flow is:

1. Open a real headed Playwright browser.
2. Complete SSO manually using your approved enterprise login flow.
3. Save the authenticated browser session to `auth/storage-state.json`.
4. Reuse that authorized session for locator crawling.

This is the same pattern commonly used for authenticated Playwright tests. It keeps credentials out of generated tests and avoids unsafe credential handling.

---

## Generated Playwright structure

```text
generated-playwright/
  package.json
  playwright.config.ts
  tsconfig.json
  .env.example

  auth/
    storage-state.json              # created by npm run auth:bootstrap

  functional_testcases/
    login/
      LoginTest_validUserCanLogin.md
      LoginTest_invalidUserCannotLogin.md

  src/
    fixtures/
      testData.ts
    pages/
      LoginPage.ts
      DashboardPage.ts
    support/
      semanticActions.ts

  tests/
    login/
      LoginTest_validUserCanLogin.spec.ts
      LoginTest_invalidUserCannotLogin.spec.ts

  test-data/
    testData.yaml
    testData.json

  locator-catalog/
    locator-catalog.json
    locator-inspector-config.json
    crawler-config.json
    crawl-report.json

  tools/
    validate-playwright-project.ts
    auth-bootstrap.ts
    authenticated-crawler.ts
    locator-inspector.ts
    apply-locator-catalog.ts
    validate-locator-catalog.ts

  source-map/
    manifest.json
    migration-contract.json
    migration-contract.md
    strict-playwright-validation-report.json
    generated-playwright-check-report.json
```

---

## Strict mapping rules

The pipeline creates this contract during ingest:

```text
workspace/<migration_name>/migration-contract.json
```

Rules enforced:

1. One Java `@Test` method becomes exactly one functional testcase Markdown file.
2. One functional testcase becomes exactly one Playwright `.spec.ts` file.
3. One Java page file/class becomes exactly one Playwright page class file.
4. Java page method names are preserved as Playwright page methods where TypeScript allows it.
5. Generated TypeScript must not contain Selenium/TestNG/Java implementation flavor.
6. Source YAML files become Playwright fixture data. Credentials and values are not hard-coded into specs.
7. Locator updates are injected directly into `src/pages/*.ts`, not into a separate page-object folder.

Forbidden in generated business TypeScript:

```text
Selenium
WebDriver
WebElement
PageFactory
@FindBy
TestNG
org.openqa
driver.*
By.*
Java imports
```

---

## Requirements

- Python 3.10+
- Node.js 18+
- DeepSeek API key for chat/code generation
- OpenAI API key for embeddings

Offline mode is available for pipeline smoke testing without API keys.

---

## Install the Python RAG tool

```bash
cd selenium_nl_playwright_rag
python -m venv .venv
```

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

macOS/Linux:

```bash
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
pip install -e .
```

Create `.env`:

```bash
cp .env.example .env
```

Windows PowerShell:

```powershell
copy .env.example .env
```

Update `.env`:

```env
DEEPSEEK_API_KEY=your_deepseek_key
DEEPSEEK_BASE_URL=https://api.deepseek.com
DEEPSEEK_MODEL=deepseek-v4-pro
OPENAI_API_KEY=your_openai_key
OPENAI_EMBEDDING_MODEL=text-embedding-3-small
# Embedding safety for very large Java/YAML files. Keep below 8192 for OpenAI embedding models.
EMBEDDING_MAX_INPUT_TOKENS=7000
EMBEDDING_CHUNK_OVERLAP_TOKENS=200
EMBEDDING_BATCH_SIZE=32
RAG_TOP_K=8
```

---

## Place your Selenium Java project

Recommended:

```text
selenium_nl_playwright_rag/
  input/
    selenium-java-project/
      src/
        pages/
        core/
        ui_base/
      tests/
      config/
      pom.xml
```

The scanner is recursive, so this also works:

```text
selenium_nl_playwright_rag/
  input/
    selenium-java-project/
      src/test/java/...
      src/main/java/...
      src/test/resources/...
```

---

## Complete one-command pipeline

```bash
python -m nl_playwright_rag run-all \
  --selenium-dir input/selenium-java-project \
  --workspace workspace/my_migration \
  --output-dir generated-playwright
```

Windows PowerShell:

```powershell
python -m nl_playwright_rag run-all `
  --selenium-dir input/selenium-java-project `
  --workspace workspace/my_migration `
  --output-dir generated-playwright
```

After completion, check:

```text
workspace/my_migration/functional_testcases/<module>/*.md
generated-playwright/functional_testcases/<module>/*.md
generated-playwright/src/pages/*.ts
generated-playwright/tests/<module>/*.spec.ts
```


---

## Module-based NL testcase generation and Playwright migration

Use this workflow when you do **not** want to migrate the entire Selenium project at once. It is useful for large enterprise projects where you want to process one module such as login, orders, claims, payments, admin, or reports.

The module workflow still follows the same safe path:

```text
Selected source module
        ↓
functional_testcases/<module>/*.md
        ↓
generated Playwright tests/<module>/*.spec.ts
```

The final Playwright project remains simple and does not copy Selenium Java implementation flavor.

### 1. Ingest once and list detected modules

```bash
python -m nl_playwright_rag ingest \
  --selenium-dir input/selenium-java-project \
  --workspace workspace/my_migration

python -m nl_playwright_rag list-modules \
  --workspace workspace/my_migration
```

Example output:

```text
login
orders
payments
admin
```

Modules are inferred from source folders first, then class names. For example:

```text
tests/login/LoginTest.java             -> login
src/pages/login/LoginPage.java         -> login
tests/orders/CreateOrderTest.java      -> orders
src/main/java/.../payments/...         -> payments
LoginJourneyTest.java with no folder    -> login-journey
```

### 2. Generate only one module's functional testcases

```bash
python -m nl_playwright_rag generate-functional-testcases \
  --workspace workspace/my_migration \
  --module login
```

Outputs:

```text
workspace/my_migration/functional_testcases/login/*.md
workspace/my_migration/nl_flows/login/*.json
workspace/my_migration/strict-nl-validation-report.json
workspace/my_migration/functional_testcases_generation_report.json
```

For faster generation on large modules, use parallel workers. Accuracy is still protected by the one-to-one mapping contract and strict validation after generation:

```bash
python -m nl_playwright_rag generate-functional-testcases \
  --workspace workspace/my_migration \
  --module login \
  --workers 6
```

The command also uses cache by default. If you rerun after no Java/YAML changes, unchanged testcases are reused instead of regenerated. To force regeneration:

```bash
python -m nl_playwright_rag generate-functional-testcases \
  --workspace workspace/my_migration \
  --module login \
  --workers 6 \
  --force
```

Recommended `.env` values for enterprise projects:

```env
NL_MAX_WORKERS=4
NL_CACHE_ENABLED=true
NL_FORCE_REGENERATE=false
RAG_TOP_K=8
```

Increase `NL_MAX_WORKERS` slowly, for example from 4 to 6 or 8, only if your DeepSeek/OpenAI account rate limits allow it. If you see rate-limit errors, reduce workers to 2 or 3.

### 3. Generate Playwright only for that module

```bash
python -m nl_playwright_rag generate-playwright \
  --workspace workspace/my_migration \
  --output-dir generated-playwright-login \
  --module login
```

Outputs:

```text
generated-playwright-login/functional_testcases/login/*.md
generated-playwright-login/tests/login/*.spec.ts
generated-playwright-login/src/pages/*.ts
generated-playwright-login/source-map/migration-contract.json       # filtered module contract
generated-playwright-login/source-map/migration-contract.full.json  # complete original contract
```

### 4. One-command module pipeline

```bash
python -m nl_playwright_rag run-module \
  --selenium-dir input/selenium-java-project \
  --workspace workspace/login_migration \
  --output-dir generated-playwright-login \
  --module login
```

Windows PowerShell:

```powershell
python -m nl_playwright_rag run-module `
  --selenium-dir input/selenium-java-project `
  --workspace workspace/login_migration `
  --output-dir generated-playwright-login `
  --module login
```

### 5. Validate only that module

```bash
python -m nl_playwright_rag validate-strict \
  --workspace workspace/login_migration \
  --output-dir generated-playwright-login \
  --module login
```

Then compile-check the generated Playwright repo:

```bash
cd generated-playwright-login
npm install
npx playwright install chromium
npm run check:all
```

### 6. Continue module by module

Repeat with another module and a separate output folder:

```bash
python -m nl_playwright_rag run-module \
  --selenium-dir input/selenium-java-project \
  --workspace workspace/orders_migration \
  --output-dir generated-playwright-orders \
  --module orders
```

This keeps debugging easy because each generated Playwright folder contains only the selected module's specs plus the page files needed by that module.

---

## Step-by-step pipeline

### 1. Ingest Java/YAML and build the RAG index

```bash
python -m nl_playwright_rag ingest \
  --selenium-dir input/selenium-java-project \
  --workspace workspace/my_migration
```

Outputs:

```text
workspace/my_migration/chunks.jsonl
workspace/my_migration/vector_store.json
workspace/my_migration/manifest.json
workspace/my_migration/migration-contract.json
workspace/my_migration/migration-contract.md
```

For complex projects with huge YAML data, long Java utility files, JDBC helpers, or API payload examples, the ingest step now automatically creates embedding-safe sub-chunks in `vector_store.json`. The source-to-target contract still uses the original Java/YAML source chunks, but the vector index never sends a single oversized input to OpenAI embeddings.

Useful tuning options in `.env`:

```env
# OpenAI text-embedding-3-* supports up to 8192 input tokens.
# 7000 leaves a safety buffer for code/YAML tokenization.
EMBEDDING_MAX_INPUT_TOKENS=7000
EMBEDDING_CHUNK_OVERLAP_TOKENS=200
EMBEDDING_BATCH_SIZE=32
```

If you still see `Invalid input`, reduce `EMBEDDING_MAX_INPUT_TOKENS` to `5000` and rerun `ingest` or `run-all` with a clean workspace.

### 2. Generate functional testcases in test-steps Markdown format

```bash
python -m nl_playwright_rag generate-functional-testcases \
  --workspace workspace/my_migration
```

Outputs:

```text
workspace/my_migration/functional_testcases/<module>/<SourceTestClass_sourceTestMethod>.md
workspace/my_migration/nl_flows/<module>/<SourceTestClass_sourceTestMethod>.json
workspace/my_migration/nl_flows_index.json
workspace/my_migration/strict-nl-validation-report.json
```

Each Markdown file follows this format:

```markdown
# Valid User Can Login

## Test Case Metadata
- Test Case ID
- Source Test Class
- Source Test Method
- Target Playwright Spec

## Functional Objective
Business objective in English.

## Test Steps
| Step | Page | Function | Action | Test Data | Expected Result |
|---:|---|---|---|---|---|
| 1 | LoginPage | open | Execute open on Login Page. | BASE_URL | The page is displayed. |
| 2 | LoginPage | login | Execute login on Login Page. | YAML data | The action completes successfully. |
```

### 3. Convert YAML data

```bash
python -m nl_playwright_rag convert-data \
  --workspace workspace/my_migration \
  --output-dir generated-playwright
```

Outputs:

```text
generated-playwright/test-data/testData.yaml
generated-playwright/test-data/testData.json
generated-playwright/src/fixtures/testData.ts
```

### 4. Generate Playwright TypeScript framework from functional English

```bash
python -m nl_playwright_rag generate-playwright \
  --workspace workspace/my_migration \
  --output-dir generated-playwright
```

Outputs:

```text
generated-playwright/src/pages/*.ts
generated-playwright/tests/<module>/*.spec.ts
generated-playwright/functional_testcases/<module>/*.md
generated-playwright/source-map/*
generated-playwright/tools/*
```

### 5. Validate strict one-to-one mapping

```bash
python -m nl_playwright_rag validate-strict \
  --workspace workspace/my_migration \
  --output-dir generated-playwright
```

The command fails if:

- any Java `@Test` is missing a functional testcase
- any Java `@Test` is missing a Playwright spec
- any Java page file is missing a Playwright page class
- any Java page method is missing in the generated Playwright page file
- generated business TypeScript contains old framework flavor

---

## Install and compile-check the generated Playwright project

```bash
cd generated-playwright
npm install
npx playwright install chromium
npm run check:all
```

`npm run check:all` runs:

```text
npm run check:fixtures     # validates generated pages, specs, fixtures, source-map, scripts
npm run typecheck          # runs tsc -p tsconfig.json --noEmit
npm run check:playwright   # runs playwright test --list to validate config/spec discovery
```

You can also run this from the Python tool:

```bash
python -m nl_playwright_rag validate-generated-playwright \
  --output-dir generated-playwright \
  --install
```

The validation report is written to:

```text
generated-playwright/source-map/generated-playwright-check-report.json
```

---

## Configure the generated Playwright project

```bash
cd generated-playwright
cp .env.example .env
```

Update:

```env
BASE_URL=https://your-application-url
TEST_ID_ATTRIBUTE=data-testid
AUTH_STORAGE_STATE=auth/storage-state.json
CRAWLER_MAX_PAGES=25
CRAWLER_MAX_DEPTH=3
```

For applications using `data-test`:

```env
TEST_ID_ATTRIBUTE=data-test
```

---

## Inspector workflow for Playwright-specific locators

The generated framework keeps locators inside each page file:

```text
src/pages/LoginPage.ts
src/pages/DashboardPage.ts
```

No separate `pageObjects` folder is generated.

### 1. Open inspector for one page

```bash
cd generated-playwright
npm run inspector:locators -- --page LoginPage --url /login
```

Useful options:

```bash
npm run inspector:locators -- --page LoginPage --url /login --pause
npm run inspector:locators -- --page DashboardPage --url /dashboard --auto
npm run inspector:locators -- --page LoginPage --url /login --test-id-attribute data-test
```

The tool will:

1. Open the real application.
2. Read the migration contract.
3. Generate Playwright-native candidates.
4. Show locator match counts.
5. Let you accept a unique locator or paste one from Playwright Inspector/codegen.
6. Save selected locators to:

```text
locator-catalog/locator-catalog.json
```

Accepted locator examples:

```ts
page.getByRole('button', { name: /login/i })
page.getByLabel(/username/i)
page.getByPlaceholder(/password/i)
page.getByTestId('login-button')
page.getByText(/locked out/i)
```

### 2. Apply selected locators directly into page files

```bash
npm run inspector:apply
```

This updates `src/pages/*.ts` with locator switch cases and typed getters.

### 3. Validate locator uniqueness

```bash
npm run inspector:validate
```

This checks that every locator in `locator-catalog.json` resolves to exactly one element on the configured page URL.

### 4. Apply from Python instead of npm

```bash
python -m nl_playwright_rag apply-inspector-locators \
  --output-dir generated-playwright
```

---

## Authenticated crawler workflow for secure SSO apps

Use this when the AUT is behind SSO and unauthenticated crawling cannot reach application pages.

### 1. Generate the Playwright project first

```bash
python -m nl_playwright_rag run-all \
  --selenium-dir input/selenium-java-project \
  --workspace workspace/my_migration \
  --output-dir generated-playwright
```

### 2. Install Playwright dependencies

```bash
cd generated-playwright
npm install
npx playwright install chromium
```

### 3. Configure `.env`

```bash
cp .env.example .env
```

Set:

```env
BASE_URL=https://secure-aut.example.com
TEST_ID_ATTRIBUTE=data-testid
AUTH_STORAGE_STATE=auth/storage-state.json
CRAWLER_MAX_PAGES=25
CRAWLER_MAX_DEPTH=3
```

### 4. Save an authenticated SSO browser session

```bash
npm run auth:bootstrap -- --url https://secure-aut.example.com
```

What happens:

1. A headed browser opens.
2. You manually complete SSO with your approved enterprise login.
3. After the application home page is visible, return to the terminal.
4. Press ENTER.
5. The tool saves:

```text
auth/storage-state.json
```

No username, password, OTP, token, or secret is requested by the tool.

### 5. Tune crawl configuration

Edit:

```text
locator-catalog/crawler-config.json
```

Example:

```json
{
  "authStorageState": "auth/storage-state.json",
  "seeds": ["/", "/dashboard", "/orders"],
  "sameOriginOnly": true,
  "maxPages": 25,
  "maxDepth": 3,
  "minConfidence": 0.72,
  "headless": true,
  "blockedUrlPatterns": ["logout", "signout", "delete", "remove", "download", "export"],
  "pageUrlHints": {
    "LoginPage": ["login"],
    "DashboardPage": ["dashboard", "home"],
    "OrdersPage": ["orders"]
  }
}
```

### 6. Run authenticated crawl

```bash
npm run crawl:auth
```

Optional overrides:

```bash
npm run crawl:auth -- --seed /dashboard --max-pages 50 --max-depth 4
npm run crawl:auth -- --headed --seed /dashboard
npm run crawl:auth -- --min-confidence 0.80
```

The crawler:

- uses `auth/storage-state.json`
- opens pages as an authenticated user
- stays same-origin by default
- avoids blocked URL patterns such as logout/delete/export
- scans reachable pages for Playwright-native locator candidates
- prefers `getByRole`, `getByLabel`, `getByPlaceholder`, `getByTestId`, `getByText`, `getByAltText`, and `getByTitle`
- saves locator updates to:

```text
locator-catalog/locator-catalog.json
locator-catalog/crawl-report.json
```

### 7. Apply crawled locators into page files

```bash
npm run inspector:apply
```

This injects locators into:

```text
src/pages/*.ts
```

### 8. Run compile checks again

```bash
npm run check:all
```

### 9. One command after auth is ready

```bash
npm run crawl:apply
```

This runs:

```text
npm run crawl:auth
npm run inspector:apply
npm run check:all
```

---

## Run generated tests

```bash
cd generated-playwright
npm test
```

Headed mode:

```bash
npm run test:headed
```

Playwright UI:

```bash
npm run ui
```

---

## Offline smoke tests included

Simple sample:

```bash
python -m nl_playwright_rag run-all \
  --selenium-dir samples/selenium-java-pom \
  --workspace workspace/sample_offline \
  --output-dir generated-playwright-sample \
  --offline
```

Complex sample with `src/pages`, `src/core`, `src/ui_base`, and adjacent `tests` folder:

```bash
python -m nl_playwright_rag run-all \
  --selenium-dir samples/complex-selenium-layout \
  --workspace workspace/complex_offline \
  --output-dir generated-playwright-complex \
  --offline
```

Compile generated Playwright output:

```bash
cd generated-playwright-complex
npm install
npm run check:all
```

Or from Python:

```bash
python -m nl_playwright_rag validate-generated-playwright \
  --output-dir generated-playwright-complex \
  --install
```

---

## Troubleshooting

### No tests detected

Run ingest and inspect the manifest:

```bash
python -m nl_playwright_rag ingest \
  --selenium-dir input/selenium-java-project \
  --workspace workspace/debug_migration

cat workspace/debug_migration/manifest.json
```

Make sure your Java test methods have `@Test` annotations or test class names such as `*Test.java`.

### Page methods are missing

Check:

```text
workspace/my_migration/migration-contract.md
```

If your framework uses unusual page naming, place those files under a folder such as `src/pages`, `pageObjects`, `screens`, or name classes with `Page`, `Screen`, or `View` suffixes.

### Generated Playwright compiles but locators are weak

Use inspector for exact pages:

```bash
cd generated-playwright
npm run inspector:locators -- --page LoginPage --url /login
npm run inspector:apply
npm run check:all
```

Or use authenticated crawling after SSO:

```bash
npm run auth:bootstrap -- --url https://secure-aut.example.com
npm run crawl:apply
```

### Authenticated crawler reaches login page again

Your saved state is probably expired or not created after full SSO completion.

Run:

```bash
npm run auth:bootstrap -- --url https://secure-aut.example.com
```

Wait until the application home/dashboard page is fully visible before pressing ENTER.

### Crawler updates wrong locator

Raise confidence and add page hints:

```json
{
  "minConfidence": 0.82,
  "pageUrlHints": {
    "DashboardPage": ["dashboard", "home"]
  }
}
```

Then rerun:

```bash
npm run crawl:auth
npm run inspector:apply
npm run check:all
```

### LLM output contains old framework flavor

The strict validator rejects it and the generator falls back to deterministic Playwright-native files. Review:

```text
workspace/my_migration/strict-playwright-validation-report.json
generated-playwright/source-map/strict-playwright-validation-report.json
```

---

## Validation performed for this package

The package was checked with:

```bash
python -m compileall -q src
PYTHONPATH=src python -m nl_playwright_rag run-all --selenium-dir samples/selenium-java-pom --workspace /tmp/secure_sample_workspace --output-dir /tmp/secure_sample_generated --offline
cd /tmp/secure_sample_generated && npm install --ignore-scripts && npm run check:fixtures && npm run typecheck && npm run check:playwright
PYTHONPATH=src python -m nl_playwright_rag run-all --selenium-dir samples/complex-selenium-layout --workspace /tmp/secure_complex_workspace --output-dir /tmp/secure_complex_generated --offline
cd /tmp/secure_complex_generated && npm install --ignore-scripts && npm run check:all
PYTHONPATH=src python -m nl_playwright_rag validate-generated-playwright --output-dir /tmp/secure_complex_generated
PYTHONPATH=src python -m nl_playwright_rag run-module --selenium-dir samples/complex-selenium-layout --workspace /tmp/module_workspace --output-dir /tmp/module_generated --module login-journey --offline
cd /tmp/module_generated && npm install --ignore-scripts && npm run check:all
```

All commands passed in the packaged build.

---

## DB and API capabilities added in this build

This build keeps the same NL-first migration path:

```text
Selenium Java evidence → functional_testcases/<module>/*.md → generated Playwright TypeScript
```

The generated Playwright framework now includes optional DB/API support for enterprise AUTs where the old Java project used JDBC clients, RestAssured, Java HTTP clients, OkHttp, Spring `RestTemplate`, or similar support classes.

The scanner records DB/API evidence in:

```text
workspace/<migration_name>/migration-contract.json
workspace/<migration_name>/migration-contract.md
```

The generated Playwright project includes:

```text
generated-playwright/
  src/
    fixtures/
      testFixtures.ts          # exposes page, api, db, data, baseUrl fixtures
      testData.ts              # converted YAML/JSON data helper
    support/
      env.ts                   # safe environment variable helpers
      api/apiClient.ts         # Playwright APIRequestContext wrapper
      db/dbClient.ts           # PostgreSQL/MySQL client wrapper
  tools/
    db-api-doctor.ts           # validates DB/API connectivity
  docs/
    DB_API_CAPABILITIES.md
  tests/examples/
    dbApiCapability.example.spec.ts
```

### Why this is not direct Java/JDBC migration

The generated framework does not copy Java JDBC implementation into TypeScript. It only uses Java source as evidence, then exposes clean Playwright-native helpers:

```ts
import { test, expect } from '../src/fixtures/testFixtures';

test('verify backend state', async ({ api, db }) => {
  const response = await api.get('/api/orders/1001');
  await api.expectOk(response);

  const status = await db.scalar<string>('select status from orders where id = $1', ['1001']);
  expect(status).toBe('READY');
});
```

### Configure API checks

Inside the generated Playwright project:

```bash
cd generated-playwright
cp .env.example .env
```

Edit `.env`:

```env
API_ENABLED=true
API_BASE_URL=https://your-secure-aut/api
API_HEALTH_PATH=/health
API_BEARER_TOKEN=
```

Run:

```bash
npm run doctor:integration
# or
npm run api:health
```

### Configure DB checks

Supported out of the box:

- PostgreSQL via `pg`
- MySQL/MariaDB via `mysql2/promise`

Edit `.env`:

```env
DB_ENABLED=true
DB_VENDOR=postgres
DB_CONNECTION_STRING=
DB_HOST=localhost
DB_PORT=5432
DB_NAME=appdb
DB_USER=app_user
DB_PASSWORD=
DB_POOL_MAX=5
DB_SSL=false
```

Run:

```bash
npm run doctor:integration
# or
npm run db:ping
```

For MySQL/MariaDB:

```env
DB_ENABLED=true
DB_VENDOR=mysql
DB_HOST=localhost
DB_PORT=3306
DB_NAME=appdb
DB_USER=app_user
DB_PASSWORD=
```

### Full end-to-end command sequence

```bash
cd selenium_nl_playwright_rag
python -m venv .venv
source .venv/bin/activate      # Windows: .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
cp .env.example .env
```

Add your keys in the RAG tool `.env`:

```env
DEEPSEEK_API_KEY=your_deepseek_key
OPENAI_API_KEY=your_openai_key
DEEPSEEK_MODEL=deepseek-v4-pro
OPENAI_EMBEDDING_MODEL=text-embedding-3-small
```

Place your Selenium Java project here, or pass its actual path:

```text
input/selenium-java-project/
  src/
    pages/
    core/
    ui_base/
  tests/
  config/
```

Generate everything:

```bash
python -m nl_playwright_rag run-all \
  --selenium-dir input/selenium-java-project \
  --workspace workspace/my_migration \
  --output-dir generated-playwright
```

Validate generated Playwright compile structure:

```bash
python -m nl_playwright_rag validate-generated-playwright \
  --output-dir generated-playwright \
  --install
```

Or from inside generated project:

```bash
cd generated-playwright
npm install
npx playwright install chromium
npm run check:all
npm run doctor:integration
```

### Secure SSO + VPN AUT workflow

For VPN/SSO applications, first connect to VPN normally, then bootstrap a legitimate session:

```bash
cd generated-playwright
npm run auth:bootstrap -- --url https://your-secure-aut
npm run crawl:auth
npm run inspector:apply
npm run check:all
```

This uses saved Playwright `storageState`. It does not bypass SSO and does not store raw credentials in test code.

## Troubleshooting: OpenAI embedding input too large

Error example:

```text
Ingest Failed with Errorcode 400 - Invalid input[8], maximum input length is 8192 tokens
```

Meaning: one scanned Java/YAML chunk was too large for the embedding model. This build fixes that by splitting large embedding inputs before calling OpenAI.

Recommended fix:

```bash
# Start with a clean workspace so the vector store is rebuilt.
rm -rf workspace/my_migration

# Linux/macOS
export EMBEDDING_MAX_INPUT_TOKENS=7000
export EMBEDDING_CHUNK_OVERLAP_TOKENS=200
export EMBEDDING_BATCH_SIZE=32

python -m nl_playwright_rag run-all \
  --selenium-dir input/selenium-java-project \
  --workspace workspace/my_migration \
  --output-dir generated-playwright
```

Windows PowerShell:

```powershell
Remove-Item -Recurse -Force workspace/my_migration -ErrorAction SilentlyContinue
$env:EMBEDDING_MAX_INPUT_TOKENS="7000"
$env:EMBEDDING_CHUNK_OVERLAP_TOKENS="200"
$env:EMBEDDING_BATCH_SIZE="32"

python -m nl_playwright_rag run-all `
  --selenium-dir input/selenium-java-project `
  --workspace workspace/my_migration `
  --output-dir generated-playwright
```

For extremely dense files, use a smaller budget:

```env
EMBEDDING_MAX_INPUT_TOKENS=5000
```

The generated `workspace/my_migration/vector_store.json` includes `sourceChunkCount` and `embeddingChunkCount`. If `embeddingChunkCount` is greater than `sourceChunkCount`, large files were split safely for vector indexing.

