import { MaterialCommunityIcons } from "@expo/vector-icons";
import { Image } from "expo-image";
import * as Linking from "expo-linking";
import { Alert, Pressable, StyleSheet, Text, View } from "react-native";

import { fontFamily, palette, panelShadow, radius } from "@/shared/theme";

import type { EvidenceItem } from "../types";

type Props = {
  items: EvidenceItem[];
};

function readExtraString(item: EvidenceItem, key: string) {
  const value = item.extra?.[key];
  return typeof value === "string" ? value : null;
}

export function EvidenceList({ items }: Props) {
  async function openSource(url: string) {
    try {
      await Linking.openURL(url);
    } catch {
      Alert.alert("打开失败", "当前无法打开这个来源链接。");
    }
  }

  return (
    <View style={styles.card}>
      <Text style={styles.title}>证据线索</Text>
      {items.length === 0 ? (
        <Text style={styles.empty}>当前没有命中的证据项。</Text>
      ) : (
        items.map((item, index) => {
          const thumbnailUrl = readExtraString(item, "thumbnail_url");
          const sourceUrl = readExtraString(item, "source_url");
          const domain = readExtraString(item, "domain");

          return (
            <View key={`${item.skill}-${item.title}-${index}`} style={styles.row}>
              <View style={styles.dot} />
              <View style={styles.body}>
                <Text style={styles.rowTitle}>{item.title}</Text>
                <Text style={styles.rowDetail}>{item.detail}</Text>

                {thumbnailUrl ? (
                  <Image
                    source={{ uri: thumbnailUrl }}
                    style={styles.thumbnail}
                    contentFit="cover"
                    transition={120}
                  />
                ) : null}

                {sourceUrl ? (
                  <View style={styles.linkBlock}>
                    <Text style={styles.linkLabel}>来源网址</Text>
                    <Text style={styles.linkText}>{sourceUrl}</Text>
                    <View style={styles.linkActions}>
                      {domain ? <Text style={styles.domainChip}>{domain}</Text> : null}
                      <Pressable
                        style={({ pressed }) => [styles.openButton, pressed && styles.openButtonPressed]}
                        onPress={() => void openSource(sourceUrl)}
                      >
                        <MaterialCommunityIcons name="open-in-new" size={14} color={palette.accentStrong} />
                        <Text style={styles.openButtonText}>打开链接</Text>
                      </Pressable>
                    </View>
                  </View>
                ) : null}

                <Text style={styles.rowMeta}>
                  {item.skill}
                  {item.source_path ? ` | ${item.source_path}` : ""}
                </Text>
              </View>
            </View>
          );
        })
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
    gap: 6,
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
  thumbnail: {
    width: "100%",
    height: 164,
    borderRadius: radius.lg,
    backgroundColor: palette.surfaceSoft,
  },
  linkBlock: {
    gap: 8,
    borderRadius: radius.lg,
    backgroundColor: "#F6F9FF",
    paddingHorizontal: 12,
    paddingVertical: 12,
  },
  linkLabel: {
    color: palette.inkSoft,
    fontSize: 11,
    lineHeight: 14,
    fontFamily: fontFamily.body,
  },
  linkText: {
    color: palette.ink,
    fontSize: 12,
    lineHeight: 18,
    fontFamily: fontFamily.body,
  },
  linkActions: {
    flexDirection: "row",
    flexWrap: "wrap",
    alignItems: "center",
    gap: 8,
  },
  domainChip: {
    color: palette.accentStrong,
    fontSize: 11,
    lineHeight: 14,
    fontWeight: "700",
    fontFamily: fontFamily.body,
    paddingHorizontal: 10,
    paddingVertical: 6,
    borderRadius: radius.pill,
    backgroundColor: "#EAF2FF",
  },
  openButton: {
    minHeight: 32,
    borderRadius: radius.pill,
    backgroundColor: "#EAF2FF",
    paddingHorizontal: 12,
    paddingVertical: 7,
    flexDirection: "row",
    alignItems: "center",
    gap: 6,
  },
  openButtonPressed: {
    transform: [{ scale: 0.98 }],
  },
  openButtonText: {
    color: palette.accentStrong,
    fontSize: 12,
    lineHeight: 16,
    fontWeight: "700",
    fontFamily: fontFamily.body,
  },
  rowMeta: {
    color: palette.lineStrong,
    fontSize: 11,
    lineHeight: 16,
    fontFamily: fontFamily.body,
  },
});
