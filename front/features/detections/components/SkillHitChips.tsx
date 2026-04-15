import { StyleSheet, Text, View } from "react-native";

import { fontFamily, palette, panelShadow, radius } from "@/shared/theme";

import type { SkillHit } from "../types";

type Props = {
  skills: SkillHit[];
};

export function SkillHitChips({ skills }: Props) {
  return (
    <View style={styles.card}>
      <Text style={styles.title}>命中技能</Text>
      <View style={styles.wrap}>
        {skills.length === 0 ? (
          <Text style={styles.empty}>当前没有命中的 skill。</Text>
        ) : (
          skills.map((skill) => (
            <View key={skill.name} style={styles.chip}>
              <Text style={styles.chipTitle}>{skill.name}</Text>
              <Text style={styles.chipMeta}>
                {Math.round((skill.risk_score || 0) * 100)}分 · {skill.status}
              </Text>
            </View>
          ))
        )}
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
    gap: 12,
    ...panelShadow,
  },
  title: {
    color: palette.ink,
    fontSize: 17,
    lineHeight: 22,
    fontWeight: "800",
    fontFamily: fontFamily.display,
  },
  wrap: {
    flexDirection: "row",
    flexWrap: "wrap",
    gap: 10,
  },
  empty: {
    color: palette.inkSoft,
    fontSize: 13,
    lineHeight: 20,
    fontFamily: fontFamily.body,
  },
  chip: {
    minWidth: "47%",
    borderRadius: radius.lg,
    backgroundColor: "#F6F9FF",
    paddingHorizontal: 12,
    paddingVertical: 12,
    gap: 4,
  },
  chipTitle: {
    color: palette.ink,
    fontSize: 13,
    lineHeight: 18,
    fontWeight: "700",
    fontFamily: fontFamily.body,
  },
  chipMeta: {
    color: palette.inkSoft,
    fontSize: 11,
    lineHeight: 16,
    fontFamily: fontFamily.body,
  },
});
