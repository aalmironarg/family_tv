import com.android.apksig.*;
import java.io.*;
import java.security.*;
import java.security.cert.X509Certificate;
import java.util.*;
class Firmar {
    public static void main(String[] args) throws Exception {
        char[] pass = System.getenv("TV_DEBUG_PASSWORD").toCharArray();
        KeyStore keys = KeyStore.getInstance("PKCS12");
        try (var in = new FileInputStream("build/piloto.p12")) {keys.load(in,pass);}
        var cert=(X509Certificate)keys.getCertificate("piloto");
        var cfg=new ApkSigner.SignerConfig.Builder("piloto",(PrivateKey)keys.getKey("piloto",pass),List.of(cert)).build();
        File apk = new File(args.length==2 ? args[1] : "build/FamilyTV.apk");
        new ApkSigner.Builder(List.of(cfg)).setInputApk(new File(args.length==2 ? args[0] : "build/entrada.apk")).setOutputApk(apk).setMinSdkVersion(28).setV1SigningEnabled(false).setV2SigningEnabled(true).setV3SigningEnabled(true).build().sign();
        var r=new ApkVerifier.Builder(apk).build().verify();
        if(!r.isVerified()) throw new Exception(r.getErrors().toString());
        System.out.println("Firma verificada. V2="+r.isVerifiedUsingV2Scheme()+", V3="+r.isVerifiedUsingV3Scheme());
    }
}
