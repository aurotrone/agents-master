import { useUser } from "./useUser";

function useIsAakashUser() {
  const user = useUser().get();
  const email = user?.email;
  const isAakashUser = email?.toLowerCase().endsWith("@aakash.com") ?? false;

  return isAakashUser;
}

export { useIsAakashUser };
