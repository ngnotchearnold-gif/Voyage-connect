import { useRouter } from "expo-router";
import { useState } from "react";
import {
    Alert,
    Image,
    ImageBackground,
    StyleSheet,
    Text,
    TextInput,
    TouchableOpacity,
    View,
} from "react-native";

export default function ForgotPassword() {
  const router = useRouter();
  const [email, setEmail] = useState("");

  const handleReset = () => {
    if (!email.trim()) {
      Alert.alert("Error", "Please enter your email address.");
      return;
    }

    Alert.alert(
      "Reset Password",
      "Password reset functionality will be connected to the backend.",
    );
  };

  return (
    <ImageBackground
      source={require("../../assets/images/background.jpg")}
      style={styles.background}
      resizeMode="cover"
    >
      <Image
        source={require("../../assets/images/password1.png")}
        style={styles.logo}
      />
      <View style={styles.header}>
        <Text style={styles.title}>Forgot Password?</Text>

        <Text style={styles.subtitle}>
          Don't worry! Enter your email address and we'll send you instructions
          to reset your password.
        </Text>
      </View>

      <View style={styles.form}>
        <Text style={styles.label}>Email Address</Text>

        <TextInput
          style={styles.input}
          placeholder="Enter your registered email"
          value={email}
          onChangeText={setEmail}
          keyboardType="email-address"
          autoCapitalize="none"
        />

        <TouchableOpacity style={styles.button} onPress={handleReset}>
          <Text style={styles.buttonText}>Send Reset Link</Text>
        </TouchableOpacity>

        <TouchableOpacity
          style={styles.back}
          onPress={() => router.replace("/signin")}
        >
          <Text style={styles.backText}>← Back to Sign In</Text>
        </TouchableOpacity>
      </View>
    </ImageBackground>
  );
}

const styles = StyleSheet.create({
  background: {
    flex: 1,
    width: "100%",
    height: "100%",
    backgroundColor: "#FFFFFF",
    padding: 100,
    justifyContent: "center",
  },

  logo: {
    width: 250,
    height: 250,
    resizeMode: "contain",
    alignSelf: "center",
    marginTop: 5,
    marginBottom: 50,
  },

  header: {
    marginBottom: 40,
  },

  title: {
    fontSize: 29,
    fontWeight: "bold",
    color: "#fff9f9",
    alignSelf: "center",
  },

  subtitle: {
    fontSize: 15,
    color: "#b2bed5",
    marginTop: 12,
    lineHeight: 23,
    alignSelf: "center",
  },

  form: {
    width: 500,
    height: 250,
    backgroundColor: "white",
    padding: 20,
    borderWidth: 3,
    borderColor: "#1e86c3",
    borderRadius: 20,
    alignSelf: "center",
  },

  label: {
    fontSize: 14,
    fontWeight: "600",
    marginBottom: 8,
    color: "#172B4D",
  },

  input: {
    height: 55,
    borderWidth: 1,
    borderColor: "#DCE3EC",
    borderRadius: 10,
    paddingHorizontal: 15,
    marginBottom: 25,
    fontSize: 15,
    color: "#81878f",
  },

  button: {
    height: 55,
    backgroundColor: "#1565C0",
    borderRadius: 10,
    justifyContent: "center",
    alignItems: "center",
  },

  buttonText: {
    color: "#FFFFFF",
    fontSize: 16,
    fontWeight: "bold",
  },

  back: {
    alignItems: "center",
    marginTop: 30,
  },

  backText: {
    color: "#1565C0",
    fontWeight: "bold",
    fontSize: 15,
  },
});
