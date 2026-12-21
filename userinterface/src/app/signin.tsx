import { useRouter } from "expo-router";
import { useState } from "react";
import {
  Image,
  ImageBackground,
  StyleSheet,
  Text,
  TextInput,
  TouchableOpacity,
  View,
} from "react-native";

export default function SignIn() {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const router = useRouter();

  return (
    <ImageBackground
      source={require("../../assets/images/background.jpg")}
      style={styles.background}
      resizeMode="cover"
    >
      <Image
        source={require("../../assets/images/logo.png")}
        style={styles.logo}
      />
      <View style={styles.header}>
        <Text style={styles.title}>Welcome Back!</Text>
        <Text style={styles.subtitle}>
          Sign in to your VoyageConnect Account.
        </Text>
      </View>

      <View style={styles.form}>
        <Text style={styles.label}>Email Address</Text>
        <TextInput
          style={styles.input}
          placeholder="Enter your email"
          value={email}
          onChangeText={setEmail}
          keyboardType="email-address"
          autoCapitalize="none"
        />

        <Text style={styles.label}>Password</Text>
        <TextInput
          style={styles.input}
          placeholder="Enter your password"
          value={password}
          onChangeText={setPassword}
          secureTextEntry
        />

        <TouchableOpacity style={styles.forgot}>
          <Text
            style={styles.forgotText}
            onPress={() => router.push("/forgotpassword")}
          >
            Forgot Password?
          </Text>
        </TouchableOpacity>

        <TouchableOpacity style={styles.button}>
          <Text style={styles.buttonText}>Sign In</Text>
        </TouchableOpacity>

        <View style={styles.footer}>
          <Text>Don't have an account? </Text>
          <TouchableOpacity>
            <Text style={styles.signup} onPress={() => router.push("/signup")}>
              Sign Up
            </Text>
          </TouchableOpacity>
        </View>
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
    width: 300,
    height: 300,
    resizeMode: "contain",
    alignSelf: "center",
    marginTop: 20,
    marginBottom: 15,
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
    color: "#aabbd7",
    marginTop: 10,
    alignSelf: "center",
  },

  form: {
    width: 500,
    height: 500,
    backgroundColor: "white",
    padding: 40,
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
    marginBottom: 22,
    fontSize: 15,
    color: "#81878f",
  },

  forgot: {
    alignSelf: "flex-end",
    marginBottom: 25,
  },

  forgotText: {
    color: "#1565C0",
    fontWeight: "600",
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

  footer: {
    flexDirection: "row",
    justifyContent: "center",
    marginTop: 30,
  },

  signup: {
    color: "#1565C0",
    fontWeight: "bold",
  },
});
