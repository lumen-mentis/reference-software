import js from "@eslint/js";
import globals from "globals";
import reactHooks from "eslint-plugin-react-hooks";
import tseslint from "typescript-eslint";

export default tseslint.config(
  { ignores: ["dist", "node_modules", "coverage"] },
  {
    extends: [js.configs.recommended, ...tseslint.configs.recommended],
    files: ["**/*.{ts,tsx,js}"],
    languageOptions: {
      ecmaVersion: 2022,
      globals: { ...globals.browser, ...globals.node },
    },
    plugins: { "react-hooks": reactHooks },
    rules: {
      ...reactHooks.configs.recommended.rules,
      // ui/ is presentational only: no HTTP, no routing, no app imports.
      "no-restricted-globals": ["error", { name: "fetch", message: "ui/ must not perform HTTP calls." }],
      "no-restricted-imports": [
        "error",
        {
          patterns: [
            { group: ["**/frontend/**", "@lumen/frontend", "@lumen/frontend/*"], message: "ui/ must not import from frontend." },
            { group: ["react-router", "react-router-dom"], message: "ui/ must not contain routing." },
          ],
        },
      ],
      "no-restricted-syntax": [
        "error",
        { selector: "JSXAttribute[name.name='dangerouslySetInnerHTML']", message: "Render untrusted text as plain text only." },
      ],
    },
  },
  {
    files: ["src/**/*.test.{ts,tsx}"],
    rules: { "no-restricted-globals": "off" },
  },
);
