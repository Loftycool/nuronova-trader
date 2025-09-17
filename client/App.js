import React, { useEffect, useRef, useState } from "react";
import { SafeAreaView, View, Text, TextInput, Pressable, FlatList, ScrollView, ActivityIndicator, StyleSheet } from "react-native";
import { getIntraday, getSwing } from "./services/api";
import { ensureNotificationPermission, alertNow } from "./utils/notifications";

const Tab = ({ label, active, onPress }) => (
  <Pressable onPress={onPress} style={[styles.tab, active && styles.tabActive]}>
    <Text style={[styles.tabText, active && styles.tabTextActive]}>{label}</Text>
  </Pressable>
);

const Stat = ({ label, value }) => (
  <View style={styles.stat}>
    <Text style={styles.statLabel}>{label}</Text>
    <Text style={styles.statValue}>{value}</Text>
  </View>
);

const Badge = ({ text }) => (
  <View style={styles.badge}><Text style={styles.badgeText}>{text}</Text></View>
);

const Card = ({ item }) => (
  <View style={styles.card}>
    <View style={styles.cardHeader}>
      <Text style={styles.cardTitle}>{item.symbol}</Text>
      <View style={styles.rowCenter}>
        <Badge text={item.segment} />
        <View style={{ width: 8 }} />
        <Badge text={item.horizon.replace("_", " ")} />
      </View>
    </View>

    <View style={styles.cardRow}>
      <Stat label="Action" value={item.action} />
      <Stat label="Conf" value={String(item.confidence)} />
      <Stat label="Qty" value={String(item.position_size)} />
    </View>

    <View style={styles.cardRow}>
      <Stat label="Entry" value={String(item.entry)} />
      <Stat label="Stop" value={String(item.stoploss)} />
      <Stat label="Target" value={String(item.target)} />
    </View>

    <Text style={styles.reason}>Why: {item.reason}</Text>
    <Text style={styles.risk}>⚠️ {item.risk_note}</Text>
  </View>
);

export default function App() {
  const [capital, setCapital] = useState("10000");
  const [tab, setTab] = useState("INTRADAY");
  const [loading, setLoading] = useState(false);
  const [intraday, setIntraday] = useState([]);
  const [swing, setSwing] = useState([]);
  const notifiedRef = useRef(new Set());

  const load = async () => {
    setLoading(true);
    try {
      const cap = parseFloat(capital) || 10000;
      const intr = await getIntraday(cap);
      const sw = await getSwing(cap);
      setIntraday(intr.items || []);
      setSwing(sw.items || []);

      // Local alert for “new” high-confidence items
      [...(intr.items || []), ...(sw.items || [])].forEach(sig => {
        const key = `${sig.segment}:${sig.symbol}:${sig.action}:${sig.horizon}`;
        if (sig.alert && !notifiedRef.current.has(key)) {
          notifiedRef.current.add(key);
          alertNow(`${sig.symbol} • ${sig.action} @ ${sig.entry} → Target ${sig.target}`);
        }
      });
    } catch (e) {
      console.warn("Fetch error:", e.message);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    ensureNotificationPermission();
    load();
    const id = setInterval(load, 60 * 1000); // refresh every 60s
    return () => clearInterval(id);
  }, []);

  const data = tab === "INTRADAY" ? intraday : swing;

  return (
    <SafeAreaView style={styles.screen}>
      <ScrollView contentContainerStyle={styles.container}>
        <View style={styles.header}>
          <Text style={styles.title}>Nuronova Trader</Text>
          <Text style={styles.subtitle}>Hinglish trade assist • paper-mode</Text>
        </View>

        <View style={styles.toolbar}>
          <View style={styles.capInputWrap}>
            <Text style={styles.label}>Capital (₹)</Text>
            <TextInput
              value={capital}
              onChangeText={setCapital}
              keyboardType="numeric"
              placeholder="10000"
              style={styles.input}
            />
          </View>
          <Pressable onPress={load} style={styles.refreshBtn}>
            <Text style={styles.refreshText}>Refresh</Text>
          </Pressable>
        </View>

        <View style={styles.tabs}>
          <Tab label="Intraday" active={tab === "INTRADAY"} onPress={() => setTab("INTRADAY")} />
          <Tab label="3-Month Swing" active={tab === "SWING"} onPress={() => setTab("SWING")} />
        </View>

        {loading ? (
          <View style={{ paddingVertical: 24 }}><ActivityIndicator /></View>
        ) : (
          <FlatList
            data={data}
            keyExtractor={(_, i) => `${tab}-${i}`}
            renderItem={({ item }) => <Card item={item} />}
            ListEmptyComponent={
              <Text style={styles.empty}>No suggestions yet — refresh or try other tab.</Text>
            }
            contentContainerStyle={{ paddingBottom: 48 }}
          />
        )}
      </ScrollView>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  screen: { flex: 1, backgroundColor: "#0b1220" },
  container: { padding: 16 },
  header: {
    marginBottom: 8,
  },
  title: { color: "#fff", fontSize: 22, fontWeight: "800" },
  subtitle: { color: "#cbd5e1", marginTop: 2 },

  toolbar: {
    marginTop: 12,
    marginBottom: 8,
    padding: 12,
    borderRadius: 16,
    backgroundColor: "rgba(255,255,255,0.06)",
    borderWidth: 1,
    borderColor: "rgba(255,255,255,0.08)",
    flexDirection: "row",
    alignItems: "flex-end",
    gap: 12,
  },
  capInputWrap: { flex: 1 },
  label: { color: "#9ca3af", marginBottom: 6 },
  input: {
    backgroundColor: "rgba(255,255,255,0.1)",
    borderColor: "rgba(255,255,255,0.15)",
    borderWidth: 1,
    borderRadius: 12,
    paddingHorizontal: 12,
    paddingVertical: 10,
    color: "#fff",
  },
  refreshBtn: {
    backgroundColor: "rgba(59,130,246,0.9)",
    paddingHorizontal: 16,
    paddingVertical: 12,
    borderRadius: 12,
    borderWidth: 1,
    borderColor: "rgba(255,255,255,0.15)",
  },
  refreshText: { color: "#fff", fontWeight: "700" },

  tabs: { flexDirection: "row", gap: 8, marginVertical: 12 },
  tab: {
    paddingVertical: 10, paddingHorizontal: 14,
    borderRadius: 999,
    backgroundColor: "rgba(255,255,255,0.08)",
    borderWidth: 1, borderColor: "rgba(255,255,255,0.12)"
  },
  tabActive: { backgroundColor: "rgba(59,130,246,0.25)", borderColor: "rgba(59,130,246,0.6)" },
  tabText: { color: "#cbd5e1", fontWeight: "600" },
  tabTextActive: { color: "#fff" },

  card: {
    marginBottom: 12,
    padding: 14,
    borderRadius: 20,
    backgroundColor: "rgba(255,255,255,0.06)",
    borderWidth: 1,
    borderColor: "rgba(255,255,255,0.08)",
    shadowOpacity: 0.2,
    shadowRadius: 12,
    shadowColor: "#000",
    shadowOffset: { width: 0, height: 6 },
  },
  cardHeader: { flexDirection: "row", justifyContent: "space-between", alignItems: "center" },
  rowCenter: { flexDirection: "row", alignItems: "center" },
  cardTitle: { color: "#fff", fontSize: 16, fontWeight: "800" },

  cardRow: { flexDirection: "row", justifyContent: "space-between", marginTop: 10 },
  stat: { flex: 1, paddingRight: 8 },
  statLabel: { color: "#94a3b8", fontSize: 11, marginBottom: 4 },
  statValue: { color: "#e5e7eb", fontWeight: "700", fontSize: 15 },

  reason: { color: "#e5e7eb", marginTop: 12 },
  risk: { color: "#fca5a5", marginTop: 6, fontStyle: "italic" },

  badge: {
    paddingHorizontal: 10, paddingVertical: 6,
    borderRadius: 999,
    backgroundColor: "rgba(255,255,255,0.1)",
    borderWidth: 1, borderColor: "rgba(255,255,255,0.15)"
  },
  badgeText: { color: "#f3f4f6", fontSize: 12, fontWeight: "700" },

  empty: { color: "#cbd5e1", textAlign: "center", paddingVertical: 24 }
});
