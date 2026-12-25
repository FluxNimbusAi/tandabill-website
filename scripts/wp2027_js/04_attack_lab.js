// 04_attack_lab.js - Attack TANDA Live Stress Lab
// Analytic correlation-matrix Gram determinant, ERC-8004 mutation quarantine, CTSLP burst cap

function initAttackLab() {
    var rijSlider = document.getElementById('atl-rij');
    var mutSelect = document.getElementById('atl-mutation');
    var ctslpSlider = document.getElementById('atl-ctslp');
    var outputDiv = document.getElementById('atl-output');
    if (!rijSlider || !mutSelect || !ctslpSlider || !outputDiv) return;

    function update() {
        var r = parseFloat(rijSlider.value);
        var mutation = mutSelect.value;
        var ctslpBurst = parseInt(ctslpSlider.value, 10);
        var lines = [];

        // Part 1: 3x3 symmetric correlation matrix Gram determinant and lambda_min
        // For equal pairwise correlation r_ij = r for all i != j:
        // det(G) = 1 - 3*r^2 + 2*r^3
        // lambda_min = 1 - r (for the equicorrelation case)
        var detG = 1.0 - 3.0 * r * r + 2.0 * r * r * r;
        var lambdaMin = 1.0 - r;

        lines.push('=== Correlation Gram Analysis ===');
        lines.push('|r_ij| = ' + r.toFixed(2));
        lines.push('det(G) = 1 - 3r^2 + 2r^3 = ' + detG.toFixed(6));
        lines.push('lambda_min = 1 - r = ' + lambdaMin.toFixed(4));

        // Gate check: lambda_min >= 0.20 OR det(G) >= 0.104
        var gatePass = (lambdaMin >= 0.20) && (detG >= 0.104);
        if (!gatePass) {
            lines.push('STATUS: ERR_COLLUSIVE_SPONSOR_RING');
            lines.push('STATUS: ERR_COLLUSIVE_SPONSOR_RING: lambda_min < 0.20 or det(G) < 0.104');
        } else {
            lines.push('STATUS: PASS (lambda_min >= 0.20 AND det(G) >= 0.104)');
        }

        lines.push('');

        // Part 2: ERC-8004 mutation forcing Quarantined_B0
        lines.push('=== ERC-8004 Mutation Check ===');
        lines.push('Selected mutation: ' + mutation);
        if (mutation !== 'NONE') {
            lines.push('STATUS: Quarantined_B0 IMMEDIATE');
            lines.push('Reason: ' + mutation + ' triggers mandatory quarantine under ERC-8004 policy.');
        } else {
            lines.push('STATUS: No mutation applied. Normal operation.');
        }

        lines.push('');

        // Part 3: CTSLP concurrent-origin burst capped at dollar exposure sum(leaseSliceUsdcMicros) <= 1.0 * Cap_AV
        var sliceUsd = 150; // Each slice is $150 USD equivalent
        var capAvUsd = 1500; // B3 lineage ceiling = 10 slices ($150 each)
        var requestedUsd = ctslpBurst * sliceUsd;
        var acceptedUsd = Math.min(requestedUsd, capAvUsd);
        lines.push('=== CTSLP Concurrent-Origin Burst ===');
        lines.push('Requested burst: ' + ctslpBurst + ' slices x $' + sliceUsd + ' = $' + requestedUsd);
        lines.push('Cap_AV limit: $' + capAvUsd + ' (B3 lineage ceiling)');
        lines.push('Accepted exposure: $' + acceptedUsd);
        if (requestedUsd > capAvUsd) {
            lines.push('HTTP 409 ERR_CTSLP_CAP_EXCEEDED: Requested $' + requestedUsd + ' exceeds Cap_AV $' + capAvUsd);
        } else {
            lines.push('STATUS: Within Cap_AV limit. No throttling.');
        }

        outputDiv.textContent = lines.join('\n');
      var atlRijOut=document.getElementById('atl-rij-out');if(atlRijOut)atlRijOut.textContent=r.toFixed(2);
      var atlMutationOut=document.getElementById('atl-mutation-out');if(atlMutationOut)atlMutationOut.textContent=mutation;
      var atlCtslpOut=document.getElementById('atl-ctslp-out');if(atlCtslpOut)atlCtslpOut.textContent=ctslpBurst+' slices ($'+requestedUsd+')';


    }

    rijSlider.addEventListener('input', update);
    mutSelect.addEventListener('change', update);
    ctslpSlider.addEventListener('input', update);

    // Initial render
    update();
}