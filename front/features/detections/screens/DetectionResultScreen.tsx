import { MaterialCommunityIcons } from "@expo/vector-icons";
import { useLocalSearchParams, useRouter } from "expo-router";
import { useEffect, useState } from "react";
import { ActivityIndicator, Pressable, ScrollView, StyleSheet, Text, View } from "react-native";
import { SafeAreaView } from "react-native-safe-area-context";

import { useAuth } from "@/features/auth";
import { ApiError } from "@/shared/api";
import { fontFamily, palette, panelShadow, radius } from "@/shared/theme";

import { detectionsApi } from "../api";
import type { DetectionResult, SimilarImageItem } from "../types";
import { EvidenceList } from "../components/EvidenceList";
import { RiskSummaryCard } from "../components/RiskSummaryCard";
import { SimilarImageGalleryCard } from "../components/SimilarImageGalleryCard";
import { SkillHitChips } from "../components/SkillHitChips";

function extractSimilarImages(input: unknown): SimilarImageItem[] {
  if (!input || typeof input !== "object") return [];
  const value = (input as { similar_images?: unknown }).similar_images;
  return Array.isArray(value) ? (value as SimilarImageItem[]) : [];
}

export function DetectionResultScreen() {
  const router = useRouter();
  const params = useLocalSearchParams<{ submissionId?: string }>();
  const { token } = useAuth();
  const [result, setResult] = useState<DetectionResult | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let cancelled = false;

    async function run() {
      if (!token || !params.submissionId) {
        setError("缺少 submissionId 或登录状态。");
        setLoading(false);
        return;
      }

      setLoading(true);
      setError(null);
      try {
        const next = await detectionsApi.getResult(token, params.submissionId);
        if (!cancelled) {
          setResult(next);
        }
      } catch (err) {
        const message = err instanceof ApiError ? err.message : "结果加载失败，请稍后重试。";
        if (!cancelled) {
          setError(message);
        }
      } finally {
        if (!cancelled) {
          setLoading(false);
        }
      }
    }

    void run();
    return () => {
      cancelled = true;
    };
  }, [params.submissionId, token]);

  return (
    <View style={styles.root}>
      <SafeAreaView style={styles.safeArea} edges={["top"]}>
        <ScrollView contentContainerStyle={styles.content} showsVerticalScrollIndicator={false}>
          <View style={styles.header}>
            <Pressable style={({ pressed }) => [styles.backButton, pressed && styles.backPressed]} onPress={() => router.back()}>
              <MaterialCommunityIcons name="chevron-left" size={18} color={palette.accentStrong} />
              <Text style={styles.backText}>返回</Text>
            </Pressable>
            <Text style={styles.pageTitle}>检测结果</Text>
          </View>

          {loading ? (
            <View style={styles.centerCard}>
              <ActivityIndicator color={palette.accentStrong} />
              <Text style={styles.centerText}>正在加载分析结果...</Text>
            </View>
          ) : error ? (
            <View style={styles.centerCard}>
              <MaterialCommunityIcons name="alert-circle-outline" size={22} color="#B52E23" />
              <Text style={styles.centerText}>{error}</Text>
            </View>
          ) : result ? (
            <>
              <RiskSummaryCard
                riskLevel={result.risk_level}
                riskScore={result.risk_score}
                summary={result.summary}
                fraudType={result.fraud_type}
                status={result.status}
              />
              <SkillHitChips skills={result.skills_triggered} />
              <SimilarImageGalleryCard items={extractSimilarImages(result.result_detail)} />
              <EvidenceList items={result.evidence} />
              <View style={styles.card}>
                <Text style={styles.sectionTitle}>建议动作</Text>
                {(result.advice.length ? result.advice : result.recommendations).length === 0 ? (
                  <Text style={styles.emptyText}>当前没有额外建议。</Text>
                ) : (
                  (result.advice.length ? result.advice : result.recommendations).map((item, index) => (
                    <Text key={`${item}-${index}`} style={styles.recommendation}>
                      {index + 1}. {item}
                    </Text>
                  ))
                )}
              </View>
            </>
          ) : null}
        </ScrollView>
      </SafeAreaView>
    </View>
  );
}

const styles = StyleSheet.create({
  root: {
    flex: 1,
    backgroundColor: palette.background,
  },
  safeArea: {
    flex: 1,
  },
  content: {
    paddingHorizontal: 16,
    paddingTop: 8,
    paddingBottom: 28,
    gap: 14,
  },
  header: {
    gap: 10,
  },
  backButton: {
    alignSelf: "flex-start",
    flexDirection: "row",
    alignItems: "center",
    gap: 4,
    paddingHorizontal: 12,
    paddingVertical: 8,
    borderRadius: radius.pill,
    backgroundColor: palette.surface,
    borderWidth: 1,
    borderColor: palette.line,
  },
  backPressed: {
    transform: [{ scale: 0.98 }],
  },
  backText: {
    color: palette.accentStrong,
    fontSize: 13,
    lineHeight: 18,
    fontWeight: "700",
    fontFamily: fontFamily.body,
  },
  pageTitle: {
    color: palette.ink,
    fontSize: 24,
    lineHeight: 30,
    fontWeight: "900",
    fontFamily: fontFamily.display,
  },
  centerCard: {
    borderRadius: radius.xl,
    backgroundColor: palette.surface,
    borderWidth: 1,
    borderColor: palette.line,
    paddingHorizontal: 18,
    paddingVertical: 24,
    alignItems: "center",
    gap: 10,
    ...panelShadow,
  },
  centerText: {
    color: palette.inkSoft,
    fontSize: 13,
    lineHeight: 20,
    textAlign: "center",
    fontFamily: fontFamily.body,
  },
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
  sectionTitle: {
    color: palette.ink,
    fontSize: 17,
    lineHeight: 22,
    fontWeight: "800",
    fontFamily: fontFamily.display,
  },
  emptyText: {
    color: palette.inkSoft,
    fontSize: 13,
    lineHeight: 20,
    fontFamily: fontFamily.body,
  },
  recommendation: {
    color: palette.inkSoft,
    fontSize: 13,
    lineHeight: 20,
    fontFamily: fontFamily.body,
  },
});
