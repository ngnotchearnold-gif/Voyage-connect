import { useRouter } from "expo-router";
import { Image, StyleSheet, Text, TouchableOpacity, View } from "react-native";

export default function HomeScreen() {
  const router = useRouter();
  return (
    <View style={styles.container}>
      <Image
        source={require("../../assets/images/logo.jpg")}
        style={styles.logo}
      />
      <Text style={styles.title}>Welcome to Voyage Connect</Text>
      <Text>Stay connected worldwide!</Text>

      <TouchableOpacity
        style={styles.signInbutton}
        onPress={() => router.push("/signin")}
      >
        <Text style={styles.signInText}>Get Started</Text>
      </TouchableOpacity>
      <TouchableOpacity
        style={styles.signupButton}
        onPress={() => router.push("/signup")}
      >
        <Text style={styles.signupText}>Sign Up</Text>
      </TouchableOpacity>
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    justifyContent: "center",
    alignItems: "center",
    backgroundColor: "#FFFFFF",
  },

  title: {
    fontSize: 25,
    fontWeight: "bold",
    color: "#1565C0",
  },

  signInbutton: {
    marginTop: 30,
    backgroundColor: "#1565C0",
    width: 300,
    height: 55,
    borderRadius: 12,
    justifyContent: "center",
    alignItems: "center",
    elevation: 4,
  },

  signInText: {
    color: "#FFFFFF",
    fontSize: 17,
    fontWeight: "bold",
  },

  signupButton: {
    width: 300,
    height: 55,
    borderWidth: 1.5,
    borderColor: "#1565C0",
    borderRadius: 12,
    justifyContent: "center",
    alignItems: "center",
    marginTop: 15,
    backgroundColor: "#FFFFFF",
  },

  signupText: {
    color: "#1565C0",
    fontSize: 16,
    fontWeight: "bold",
  },

  logo: {
    width: 280,
    height: 280,
    resizeMode: "contain",
    alignSelf: "center",
    marginTop: 20,
    marginBottom: 30,
  },
});
