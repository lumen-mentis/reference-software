import generated from "../generated/public-profile.json";

/** Public, build-time profile metadata (display-only fields). */
export interface PublicProfile {
  profile_id: string;
  version: string;
  name: string;
  description: string;
  roles: string[];
}

function readProfile(value: unknown): PublicProfile {
  const record = (typeof value === "object" && value !== null ? value : {}) as Record<string, unknown>;
  const text = (key: string) => (typeof record[key] === "string" ? (record[key] as string) : "");
  return {
    profile_id: text("profile_id"),
    version: text("version"),
    name: text("name"),
    description: text("description"),
    roles: Array.isArray(record.roles) ? record.roles.filter((role): role is string => typeof role === "string") : [],
  };
}

export const publicProfile: PublicProfile = readProfile(generated);
