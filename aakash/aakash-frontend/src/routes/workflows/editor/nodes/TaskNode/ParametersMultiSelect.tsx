import { MultiSelect } from "@/components/ui/multi-select";
import { useWorkflowParametersStore } from "@/store/WorkflowParametersStore";
import { HelpTooltip } from "@/components/HelpTooltip";
import { helpTooltips } from "../../helpContent";
import { useCredentialsQuery } from "@/routes/workflows/hooks/useCredentialsQuery";
import { useAakashCredentialSourceAvailable } from "@/routes/workflows/hooks/useAakashCredentialSourceAvailable";
import { useMemo } from "react";
import { parameterIsAakashCredential } from "../../types";

type Props = {
  availableOutputParameters: Array<string>;
  parameters: Array<string>;
  onParametersChange: (parameters: Array<string>) => void;
  disabled?: boolean;
};

const CREDENTIALS_PAGE_SIZE = 100;

function ParametersMultiSelect({
  availableOutputParameters,
  parameters,
  onParametersChange,
  disabled = false,
}: Props) {
  const aakashCredentialSourceAvailable =
    useAakashCredentialSourceAvailable();
  const { parameters: workflowParameters } = useWorkflowParametersStore();

  // Fetch credentials to check for orphaned Aakash credential parameters
  const { data: credentials = [], isSuccess } = useCredentialsQuery({
    enabled: aakashCredentialSourceAvailable,
    page_size: CREDENTIALS_PAGE_SIZE,
  });

  // Get the set of credential IDs that exist in the vault
  const credentialIdsInVault = useMemo(
    () => new Set(credentials.map((c) => c.credential_id)),
    [credentials],
  );

  const keys = workflowParameters
    .map((parameter) => parameter.key)
    .concat(availableOutputParameters);

  // Build options with warning labels for orphaned Aakash credential parameters
  const options = useMemo(() => {
    return keys.map((key) => {
      const param = workflowParameters.find((p) => p.key === key);

      // Check if this is an orphaned Aakash credential parameter
      const isOrphanedCredential =
        isSuccess &&
        credentials.length < CREDENTIALS_PAGE_SIZE &&
        param &&
        param.parameterType === "credential" &&
        parameterIsAakashCredential(param) &&
        !credentialIdsInVault.has(param.credentialId);

      return {
        label: isOrphanedCredential ? `⚠️ ${key} (missing credential)` : key,
        value: key,
      };
    });
  }, [
    keys,
    workflowParameters,
    isSuccess,
    credentials.length,
    credentialIdsInVault,
  ]);

  return (
    <div className="space-y-2">
      <header className="flex gap-2">
        <h1 className="text-xs text-tertiary-foreground">Inputs</h1>
        <HelpTooltip content={helpTooltips["task"]["parameters"]} />
      </header>
      <MultiSelect
        value={parameters}
        onValueChange={onParametersChange}
        options={options}
        maxCount={50}
        disabled={disabled}
      />
    </div>
  );
}

export { ParametersMultiSelect };
