import { StyleSheet, Text, View } from "react-native";

import { fontFamily, palette, panelShadow, radius } from "@/shared/theme";

type Props = {
  riskLevel: string | null;
  riskScore: number | null;
  summary: string | null;
  fraudType: string | null;
  status: string;
};

const toneMap: Record<string, { bg: string; text: string }> = {
  high: { bg: "#FFE3E0", text: "#B52E23" },
  medium: { bg: "#FFF0D6", text: "#A86100" },
  low: { bg: "#E7F3FF", text: "#265EA8" },
  info: { bg: "#EEF4FF", text: palette.accentStrong },
  processing: { bg: "#EEF4FF", text: palette.accentStrong },
  failed: { bg: "#FFE3E0", text: "#B52E23" },
};

export function RiskSummaryCard({
  riskLevel,
  riskScore,
  summary,
  fraudType,
  status,
}: Props) {
  const key = (riskLevel || status || "info").toLowerCase();
  const tone = toneMap[key] ?? toneMap.info;
  const scoreLabel =
    typeof riskScore === "number" ? `${Math.round(riskScore * 100)} / 100` : "未评分";

  return (
    <View style={styles.card}>
      <View style={[styles.badge, { backgroundColor: tone.bg }]}>
        <Text style={[styles.badgeText, { color: tone.text }]}>
          {(riskLevel || status || "info").toUpperCase()}
        </Text>
      </View>
      <Text style={styles.title}>风险摘要</Text>
      <Text style={styles.summary}>{summary || "当前还没有可展示的分析摘要。"}</Text>
      <View style={styles.metaRow}>
        <View style={styles.metaItem}>
          <Text style={styles.metaLabel}>风险分</Text>
          <Text style={styles.metaValue}>{scoreLabel}</Text>
        </View>
        <View style={styles.metaItem}>
          <Text style={styles.metaLabel}>类型</Text>
          <Text style={styles.metaValue}>{fraudType || "待判断"}</Text>
        </View>
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  card: {
    borderRadius: radius.xl,
    backgroundColor: palette.surface,
    borderWidth: 1,
    borderColor: palette.line,
    paddingHorizontal: 18,
    paddingVertical: 18,
    gap: 10,
    ...panelShadow,
  },
  badge: {
    alignSelf: "flex-start",
    paddingHorizontal: 10,
    paddingVertical: 6,
    borderRadius: radius.pill,
  },
  badgeText: {
    fontSize: 11,
    lineHeight: 14,
    fontWeight: "800",
    fontFamily: fontFamily.body,
  },
  title: {
    color: palette.ink,
    fontSize: 18,
    lineHeight: 24,
    fontWeight: "900",
    fontFamily: fontFamily.display,
  },
  summary: {
    color: palette.inkSoft,
    fontSize: 13,
    lineHeight: 20,
    fontFamily: fontFamily.body,
  },
  metaRow: {
    flexDirection: "row",
    gap: 12,
  },
  metaItem: {
    flex: 1,
    borderRadius: radius.lg,
    backgroundColor: "#F6F9FF",
    paddingHorizontal: 12,
    paddingVertical: 12,
    gap: 4,
  },
  metaLabel: {
    color: palette.inkSoft,
    fontSize: 11,
    lineHeight: 14,
    fontFamily: fontFamily.body,
  },
  metaValue: {
    color: palette.ink,
    fontSize: 14,
    lineHeight: 19,
    fontWeight: "700",
    fontFamily: fontFamily.body,
  },
});
