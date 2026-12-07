package secunpack;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;
class BridgeExtensionTest {
 @Test void rejectsRemote(){assertThrows(IllegalArgumentException.class,()->BridgeExtension.endpoint("http://example.com","/bridge/health"));}
 @Test void acceptsLoopback(){assertEquals("127.0.0.1",BridgeExtension.endpoint("http://127.0.0.1:8790","/bridge/health").getHost());}
}
