import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.time.Duration;

public class HelloLlm {
    public static void main(String[] args) throws Exception {
        String baseUrl = System.getenv().getOrDefault(
                "OLLAMA_BASE_URL", "http://localhost:11434");
        String model = System.getenv().getOrDefault("CHAT_MODEL", "qwen3:8b");

        String body = """
                {
                  "model": "%s",
                  "messages": [{"role": "user", "content": "用三句话解释什么是大语言模型。"}],
                  "stream": false
                }
                """.formatted(model);

        HttpClient client = HttpClient.newBuilder()
                .connectTimeout(Duration.ofSeconds(10))
                .build();

        HttpRequest request = HttpRequest.newBuilder()
                .uri(URI.create(baseUrl + "/api/chat"))
                .header("Content-Type", "application/json")
                .POST(HttpRequest.BodyPublishers.ofString(body))
                .build();

        HttpResponse<String> response = client.send(
                request, HttpResponse.BodyHandlers.ofString());

        System.out.println(response.body());
    }
}
