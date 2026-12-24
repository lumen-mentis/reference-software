import { render } from "@testing-library/react";
import { MemoryRouter, useLocation } from "react-router-dom";
import { App } from "../App";
import { AuthProvider } from "../auth/AuthContext";

export const currentPath = { value: "" };

function LocationProbe() {
  const location = useLocation();
  currentPath.value = location.pathname;
  return null;
}

export function renderApp(initialPath: string) {
  return render(
    <MemoryRouter initialEntries={[initialPath]}>
      <AuthProvider>
        <LocationProbe />
        <App />
      </AuthProvider>
    </MemoryRouter>,
  );
}
