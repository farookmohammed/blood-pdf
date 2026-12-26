// Encrypts a file to certificates with PDFBox, or prints what PDFBox reads from one.
//   java -cp pdfbox-app.jar CertEncrypt.java encrypt IN OUT BITS CERT.pem...
//   java -cp pdfbox-app.jar CertEncrypt.java text IN KEY.p12        (password "x", alias "k")
import java.io.*;
import java.security.cert.*;
import org.apache.pdfbox.Loader;
import org.apache.pdfbox.pdmodel.PDDocument;
import org.apache.pdfbox.pdmodel.encryption.*;
import org.apache.pdfbox.text.PDFTextStripper;

public class CertEncrypt {
    public static void main(String[] a) throws Exception {
        if (a[0].equals("text")) {
            for (int i = 1; i + 1 < a.length; i += 2)
                try (PDDocument d = Loader.loadPDF(new File(a[i]), "x", new FileInputStream(a[i + 1]), "k")) {
                    AccessPermission p = d.getCurrentAccessPermission();
                    System.out.println(a[i] + ": owner=" + p.isOwnerPermission() + " print=" + p.canPrint() + " copy=" + p.canExtractContent()
                        + " title=" + d.getDocumentInformation().getTitle() + " text=" + new PDFTextStripper().getText(d).replace("\n", "|"));
                } catch (Exception e) { System.out.println(a[i] + ": " + e); }
            return;
        }
        PublicKeyProtectionPolicy policy = new PublicKeyProtectionPolicy();
        for (int i = 4; i < a.length; i++) {
            PublicKeyRecipient r = new PublicKeyRecipient();
            try (InputStream s = new FileInputStream(a[i])) { r.setX509((X509Certificate) CertificateFactory.getInstance("X.509").generateCertificate(s)); }
            AccessPermission p = new AccessPermission();
            p.setCanPrint(false);
            p.setCanModify(false);
            r.setPermission(p);
            policy.addRecipient(r);
        }
        policy.setEncryptionKeyLength(Integer.parseInt(a[3]));
        try (PDDocument d = Loader.loadPDF(new File(a[1]))) {
            d.protect(policy);
            d.save(a[2]);
        }
    }
}
