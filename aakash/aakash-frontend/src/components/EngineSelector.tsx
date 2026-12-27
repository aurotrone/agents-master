import type { ReactNode } from "react";

import { RunEngine } from "@/api/types";
import { useFeatureFlag } from "@/hooks/useFeatureFlag";
import { DISABLE_LEGACY_ENGINES_FLAG } from "@/util/featureFlags";
import { HelpTooltip } from "./HelpTooltip";
import { Label } from "./ui/label";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "./ui/select";
import { BadgeLabel, type BadgeVariant } from "./BadgeLabel";

const DEFAULT_ENGINE_VALUE = "default";

type EngineOption = {
  value: RunEngine | typeof DEFAULT_ENGINE_VALUE;
  label: ReactNode;
  badge?: string;
  badgeVariant?: BadgeVariant;
};

type Props = {
  value: RunEngine | null;
  onChange: (value: RunEngine | null) => void;
  className?: string;
  availableEngines?: Array<RunEngine>;
};

const engineOptions: Array<EngineOption & { value: RunEngine }> = [
  {
    value: RunEngine.AakashV3,
    label: "Aakash 3.0",
    badge: "Recommended",
    badgeVariant: "success",
  },
  {
    value: RunEngine.AakashV1,
    label: "Aakash 1.0",
    badge: "Legacy",
    badgeVariant: "default",
  },
  {
    value: RunEngine.AakashV2,
    label: "Aakash 2.0",
    badge: "Legacy",
    badgeVariant: "default",
  },
  {
    value: RunEngine.OpenaiCua,
    label: "OpenAI CUA",
    badge: "Enterprise",
    badgeVariant: "warning",
  },
  {
    value: RunEngine.AnthropicCua,
    label: "Anthropic CUA",
    badge: "Enterprise",
    badgeVariant: "warning",
  },
];

const defaultEngines: Array<RunEngine> = [
  RunEngine.AakashV1,
  RunEngine.AakashV3,
  RunEngine.OpenaiCua,
  RunEngine.AnthropicCua,
];

const defaultOption: EngineOption = {
  value: DEFAULT_ENGINE_VALUE,
  label: "Default",
};

function RunEngineSelector({
  value,
  onChange,
  className,
  availableEngines,
}: Props) {
  const engines = availableEngines ?? defaultEngines;
  const visibleEngines =
    value && !engines.includes(value) ? [...engines, value] : engines;
  const options: Array<EngineOption> = [
    defaultOption,
    ...engineOptions.filter((opt) => visibleEngines.includes(opt.value)),
  ];
  const selectValue = value ?? DEFAULT_ENGINE_VALUE;
  const selectedOption = options.find((opt) => opt.value === selectValue);

  return (
    <Select
      value={selectValue}
      onValueChange={(next) =>
        onChange(next === DEFAULT_ENGINE_VALUE ? null : (next as RunEngine))
      }
    >
      <SelectTrigger className={className}>
        <SelectValue>
          {selectedOption && (
            <BadgeLabel
              label={selectedOption.label}
              badge={selectedOption.badge}
              badgeVariant={selectedOption.badgeVariant}
            />
          )}
        </SelectValue>
      </SelectTrigger>
      <SelectContent>
        {options.map((option) => (
          <SelectItem key={option.value} value={option.value}>
            <BadgeLabel
              label={option.label}
              badge={option.badge}
              badgeVariant={option.badgeVariant}
            />
          </SelectItem>
        ))}
      </SelectContent>
    </Select>
  );
}

type BlockEngineRowProps = Props & { tooltip?: string };

const LEGACY_ENGINES: ReadonlyArray<RunEngine> = [
  RunEngine.AakashV1,
  RunEngine.AakashV2,
];

// With legacy engines disabled, 1.0 and 2.0 are not offered; a block that already holds one still shows it, since
// the selector lists the current value, so it can move off but not back.
function BlockEngineRow({
  tooltip,
  availableEngines,
  ...props
}: BlockEngineRowProps) {
  const legacyEnginesDisabled =
    useFeatureFlag(DISABLE_LEGACY_ENGINES_FLAG) === true;
  return (
    <div className="flex items-center justify-between">
      <div className="flex gap-2">
        <Label className="text-xs font-normal text-tertiary-foreground">
          Engine
        </Label>
        {tooltip && <HelpTooltip content={tooltip} />}
      </div>
      <RunEngineSelector
        {...props}
        availableEngines={
          legacyEnginesDisabled
            ? (availableEngines ?? defaultEngines).filter(
                (engine) => !LEGACY_ENGINES.includes(engine),
              )
            : availableEngines
        }
      />
    </div>
  );
}

export { BlockEngineRow, RunEngineSelector };
