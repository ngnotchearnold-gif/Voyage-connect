import { Ionicons } from "@expo/vector-icons";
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

export default function SignUp() {
  const router = useRouter();
  const [showPassword, setShowPassword] = useState(false);

  const [full_name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");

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
        <Text style={styles.title}>Create Account</Text>
        <Text style={styles.subtitle}>
          Join us and stay connected worldwide.
        </Text>
      </View>

      <View style={styles.form}>
        <Text style={styles.label}>Full Name</Text>
        <TextInput
          style={styles.input}
          placeholder="Enter your full name"
          value={full_name}
          onChangeText={setName}
        />

        <Text style={styles.label}>Email Address</Text>
        <TextInput
          style={styles.input}
          placeholder="Enter your email"
          value={email}
          onChangeText={setEmail}
          keyboardType="email-address"
          autoCapitalize="none"
        />

        <View style={styles.passwordContainer}>
          <TextInput
            style={styles.passwordInput}
            placeholder="Password"
            value={password}
            onChangeText={setPassword}
            secureTextEntry={!showPassword}
          />

          <TouchableOpacity onPress={() => setShowPassword(!showPassword)}>
            <Ionicons
              name={showPassword ? "eye-off" : "eye"}
              size={22}
              color="#64748B"
            />
          </TouchableOpacity>
        </View>

        <TouchableOpacity style={styles.button}>
          <Text style={styles.buttonText}>Create Account</Text>
        </TouchableOpacity>

        {/* Social Sign Up Divider */}
        <View style={styles.dividerContainer}>
          <View style={styles.line} />
          <Text style={styles.orText}>OR SIGN UP WITH</Text>
          <View style={styles.line} />
        </View>

        <View style={styles.signupContainer}>
          {/* Google Sign Up */}
          <TouchableOpacity
            style={styles.socialButton}
            onPress={() =>
              Alert.alert("Google", "Google authentication coming soon.")
            }
          >
            <Image
              source={require("../../assets/images/google.png")}
              style={styles.googleLogo}
            />
            <Text style={styles.socialText}>Continue with Google</Text>
          </TouchableOpacity>

          {/* Apple Sign Up */}
          <TouchableOpacity
            style={styles.socialButton}
            onPress={() =>
              Alert.alert("Apple", "Apple authentication coming soon.")
            }
          >
            <Image
              source={require("../../assets/images/apple.png")}
              style={styles.appleLogo}
            />
            <Text style={styles.socialText}>Continue with Apple</Text>
          </TouchableOpacity>
        </View>

        <View style={styles.footer}>
          <Text>Don't have an account? </Text>
          <TouchableOpacity>
            <Text style={styles.signin} onPress={() => router.push("/signin")}>
              Sign In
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
    height: 70,
  },

  input: {
    height: 55,
    color: "#81878f",
    borderWidth: 1,
    borderColor: "#DCE3EC",
    borderRadius: 5,
    paddingHorizontal: 15,
    paddingVertical: 5,
    marginBottom: 22,
    fontSize: 15,
  },

  forgot: {
    alignSelf: "flex-end",
    marginBottom: 25,
  },

  forgotText: {
    color: "#1565C0",
    fontWeight: "600",
  },

  passwordContainer: {
    flexDirection: "row",
    alignItems: "center",
    borderWidth: 1,
    borderColor: "#DCE3EC",
    borderRadius: 5,
    paddingHorizontal: 15,
    height: 33,
    marginBottom: 15,
  },

  passwordInput: {
    color: "#81878f",
    flex: 1,
    height: "100%",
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
    marginTop: 20,
  },

  signin: {
    color: "#1565C0",
    fontWeight: "bold",
  },

  dividerContainer: {
    flexDirection: "row",
    alignItems: "center",
    marginVertical: 25,
  },

  line: {
    flex: 1,
    height: 1,
    backgroundColor: "#DCE3EC",
  },

  orText: {
    marginHorizontal: 12,
    color: "#7A869A",
    fontSize: 12,
    fontWeight: "600",
  },

  signupContainer: {
    display: "flex",
    flexDirection: "row",
    gap: 15,
    justifyContent: "center",
  },

  socialButton: {
    height: 45,
    borderWidth: 1,
    borderColor: "#DCE3EC",
    borderRadius: 10,
    flexDirection: "row",
    justifyContent: "center",
    alignItems: "center",
    marginBottom: 5,
    backgroundColor: "#FFFFFF",
    padding: 10,
  },

  googleLogo: {
    width: 17,
    height: 17,
    marginRight: 12,
  },

  appleLogo: {
    width: 19,
    height: 19,
    marginRight: 12,
  },

  socialText: {
    fontSize: 15,
    fontWeight: "600",
    color: "#172B4D",
  },
});
