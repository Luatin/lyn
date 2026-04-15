import { StyleSheet, Text, View } from "react-native";

import { fontFamily, palette, panelShadow, radius } from "@/shared/theme";

import type { EvidenceItem } from "../types";

type Props = {
  items: EvidenceItem[];
};

export function EvidenceList({ items }: Props) {
  return (
    <View style={styles.card}>
      <Text style={styles.title}>证据线索</Text>
      {items.length === 0 ? (
        <Text style={styles.empty}>当前没有命中的证据项。</Text>
      ) : (
        items.map((item, index) => (
          <View key={`${item.skill}-${item.title}-${index}`} style={styles.row}>
            <View style={styles.dot} />
            <View style={styles.body}>
              <Text style={styles.rowTitle}>{item.title}</Text>
              <Text style={styles.rowDetail}>{item.detail}</Text>
              <Text style={styles.rowMeta}>
                {item.skill}
                {item.source_path ? ` · ${item.source_path}` : ""}
              </Text>
            </View>
          </View>
        ))
      )}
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
  empty: {
    color: palette.inkSoft,
    fontSize: 13,
    lineHeight: 20,
    fontFamily: fontFamily.body,
  },
  row: {
    flexDirection: "row",
    gap: 10,
  },
  dot: {
    width: 10,
    height: 10,
    borderRadius: 999,
    marginTop: 6,
    backgroundColor: palette.accentStrong,
  },
  body: {
    flex: 1,
    gap: 4,
  },
  rowTitle: {
    color: palette.ink,
    fontSize: 14,
    lineHeight: 19,
    fontWeight: "700",
    fontFamily: fontFamily.body,
  },
  rowDetail: {
    color: palette.inkSoft,
    fontSize: 13,
    lineHeight: 19,
    fontFamily: fontFamily.body,
  },
  rowMeta: {
    color: palette.lineStrong,
    fontSize: 11,
    lineHeight: 16,
    fontFamily: fontFamily.body,
  },
});
