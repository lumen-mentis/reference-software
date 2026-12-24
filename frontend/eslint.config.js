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
      "no-restricted-syntax": [
        "error",
        { selector: "JSXAttribute[name.name='dangerouslySetInnerHTML']", message: "Render untrusted text as plain text only." },
        { selector: "MemberExpression[object.name='document'][property.name='cookie']", message: "Auth uses an HttpOnly cookie; never read it." },
      ],
      "no-restricted-globals": [
        "error",
        { name: "localStorage", message: "Do not persist auth or user data in the browser." },
        { name: "sessionStorage", message: "Do not persist auth or user data in the browser." },
      ],
    },
  },
);
