<template>
  <div v-if="visible" class="agreement-modal-overlay" @click="closeModal">
    <div class="agreement-modal-content" @click.stop>
      <div class="agreement-header">
        <h3>数据使用许可协议</h3>
        <!-- <button class="close-btn" @click="closeAgreement">✕</button> -->
      </div>
      <div class="agreement-body">
        <p style="text-align: right; margin: 0 0 1em">
          发布时间：2026年3月12日<br />
          生效时间：2026年3月12日
        </p>
        <p>
          在购买并使用本数据前，您必须仔细阅读并同意以下条款。当您点击同意确认本数据使用许可协议（“本协议”）或向鹿明科技(苏州)有限公司（以下简称“我方”）完成支付，即代表您已充分理解、认可并承诺严格遵守本数据使用许可协议（以下简称“本协议”）的全部内容。
        </p>

        <h4>第一条 数据使用授权</h4>
        <p>
          <strong>1. 授权：</strong
          >在您全额支付了您所希望被授权许可使用的数据集（以下简称“本产品”）的对价后，我方将授予您本产品的非独占、不可转让、不可分许可的数据使用许可权利。
        </p>
        <p>
          2.
          若我方根据本协议的相关规定（包括并不限于本协议第三条的规定），判断您属于限制使用本产品的对象或可能违反使用限制的，我方可拒绝对您的数据使用授权许可。
        </p>
        <p>
          <strong>3. 授权范围：</strong
          >您仅可为您个人研究、您组织内部模型研发等数据应用之目的，在您或您组织内部使用本数据集。除非您另行取得我方的事先书面同意，任何超出此范围的用途均被明确禁止。
        </p>

        <h4>第二条 知识产权与保密</h4>
        <p>
          1.
          本产品的全部知识产权、所有权及一切相关权益，均归我方所有，并受相关法律法规保护。本协议不构成任何本产品的知识产权的转让。您理解并同意，您对本产品的任何使用行为均不意味着获得任何形式的知识产权所有权或共有权。您不得擅自对本协议项下的任何产品进行复制、传播、解密、修改、反汇编、反编译、反向工程、破译等侵权行为，不得将本产品的任何内容申请任何知识产权。
        </p>
        <p>
          2.
          本产品及本产品相关信息均为我方的保密信息，您仅可将用于前述授权范围，除向您单体组织内部的有必要接触本产品的人员披露以外，不得向其他任何无关单位和个人泄露，不得以任何形式（包括但不限于销售、出租、出借、公开、共享、网络传播）将本产品集或其任何部分提供给任何第三方，不得将所获知的保密信息向任何第三方泄露、转让、许可使用。
        </p>

        <h4>第三条 您的使用承诺与禁止行为</h4>
        <p>您在此郑重承诺，将严格遵守以下规定，并承担全部责任：</p>
        <ul>
          <li>您为本产品支付的金钱来源应合法合规。</li>
          <li>
            您应为合法的中国公民或在中国合法注册的主体；您应不属于任何国家、国际组织或地域实施的贸易限制、制裁或其他法律、规则限制的对象。
          </li>
          <li>
            您应确保不会违反适用的出口管制法规将本产品直接或间接转售、出口、再出口或转移给出口管制法规禁止或限制的个人或主体，包括但不限于位于伊朗、朝鲜、叙利亚、古巴等被适用法律禁运或限制的国家和地区的任何个人或实体。
          </li>
          <li>
            您应确保本产品最终用途为民事用途。您应进一步确认并确保本产品及基于本产品的开发、训练或改进成果不会直接或间接被用于、转移、转售或提供给出口管制法规和经济制裁法规禁止或限制的军事用途或其他用途，包括但不限于核、生化武器、导弹、大规模杀伤性武器、恐怖主义、侵犯人权及其它受限制的军事用途等。
          </li>
          <li>您应确保本产品仅在中国使用，您不得私自将本产品进行任何跨境传输。</li>
          <li>
            您应采取充分且必要的安全措施、技术和管理措施，保证本产品数据安全、防止数据泄露、丢失或未授权访问，并仅限必要人员在必要范围内接触本产品的数据。在发生数据泄露或其他安全事件时，您应立即采取补救措施，减轻损害后果，并及时向我方通报事件详情和所采取的应急措施。
          </li>
          <li>
            其他：您应严格遵守中华人民共和国关于数据使用、传输、保管、出口管制等相关法律法规，包括并不限于《中华人民共和国刑法》《中华人民共和国网络安全法》《中华人民共和国数据安全法》《中华人民共和国个人信息保护法》《中华人民共和国网络数据安全管理条例》《中华人民共和国技术进出口管理条例》《中华人民共和国出口管制法》《中华人民共和国两用物项出口管制条例》等有关技术、数据安全、进出口等的法律、法规、政府指令及行政法令等。
          </li>
        </ul>

        <h4>第四条 免责声明</h4>
        <p>您完全理解并确认：</p>
        <ul>
          <li>
            1.
            您对本产品的所有使用行为及其产生的任何后果（包括但不限于模型效果、合规问题、第三方索赔）独立承担全部法律责任。
          </li>
          <li>
            2.
            我方不就您对数据的使用方式、使用后果承担任何责任。若因您违反本协议或任何适用法律使用数据，导致您自身、任何第三方遭受任何损失、面临任何投诉、处罚或诉讼的，您应自行承担负责解决。若由此给我方造成损失等的，应根据本协议的第五条承担相应的责任。
          </li>
        </ul>

        <h4>第五条 个人信息</h4>
        <p>
          <strong>1. 个人信息的收集和使用等</strong><br />
          您同意将您的姓名、手机号码、所属公司名称、邮箱地址、微信号、通信地址等信息提供给我方，您点击确认本协议，即视为您同意我方可基于本协议而收集、使用您的上述个人信息。
        </p>
        <p>
          若您同意授权并提供的上述信息涉及他人的个人信息，您需确保您已经取得对应个人主体的合法及充分的授权。
        </p>
        <p>
          我方收集您的个人信息将用于与您联络、确认您的身份、签署协议、本协议的履行、为您提供服务以及与本产品许可相关的基本服务。
        </p>
        <p>
          我方可能会委托第三方（例如协助我们开发和运维商城的第三方）处理您的个人信息。对我方委托处理个人信息的第三方，我方会要求其按照我方的要求、本协议的约定以及适用的法律法规要求的保密和安全措施来处理个人信息。
        </p>
        <p>我方收集和产生的个人信息将存储在中华人民共和国境内。</p>
        <p>
          我方会存储您的个人信息以满足我方的正当业务需求。当我方没有这些需要使用到您的个人信息的正当业务需求时或者是适用的法律法规规定的留存时间届满时，我们会删除您的个人信息或者对其进行匿名化处理。
        </p>
        <p>
          <strong>2. 联系我们</strong><br />
          如您希望访问、更正、更新或者删除您的个人信息等的，您可以通过下述联系方式联系我们。
        </p>
        <p>
          鹿明科技(苏州)有限公司<br />
          地址：江苏省苏州市吴中区南湖路56号融新产业园二期3幢11楼<br />
          联系方式：data@lumosbot.tech
        </p>

        <h4>第六条 违约与协议终止</h4>
        <p>
          一旦我方发现或合理怀疑您违反本协议或任何适用的法律违法违规使用数据，我方有权立即单方终止授权，并要求您立即停止违约、违法违规行为，采取补救措施，同时销毁所有数据副本。此外，我方保留追究您法律责任的一切权利，您需要承担给我方或我方关联方造成的全部直接和间接损失。
        </p>
        <p>
          若因您违反本协议或适用法律使用本产品，导致任何第三方向我方提出索赔、诉讼或导致我方受到任何刑事或行政处罚的，您应负责处理并承担全部费用（包括合理的律师费），并赔偿我方因此遭受的全部损失。
        </p>

        <h4>第七条 争议解决</h4>
        <p>
          若因本协议或本协议相关的事项产生争议并无法友好协商解决的，可向我方所在地有管辖权的人民法院提起诉讼解决。
        </p>

        <h4>第八条 其他</h4>
        <p>
          1.
          我们在确认您的需求并收到本产品的相应对价后的预计3-7日内交付本产品，您知悉并同意本产品为虚拟产品，售出后不支持退换。
        </p>
        <p>
          2.
          您在此知悉并同意，我方将有权不时修订本协议并进行公布，您应同样遵守我方不时修订之内容。若您在协议修订公布后继续使用本产品，即视为您接受修订后的协议。
        </p>
        <p>3. 若本协议的履行涉及您的个人信息收集的，则遵守我方另行制定的隐私政策。</p>
        <p>4. 若因不可抗力致不能实现本协议目的的，我方有权解除协议，并无需承担任何责任。</p>
        <p>若您需要购买我方的定制化内容的，可通过data@lumosbot.tech与我方进行联系。</p>
      </div>
      <div class="agreement-footer">
        <button
          class="btn-submit"
          :class="{ 'btn-disabled': countdown > 0 }"
          style="width: 160px; padding: 0.6rem"
          :disabled="countdown > 0"
          @click="closeModal"
        >
          {{ countdown > 0 ? `我已阅读 (${countdown}s)` : '我已阅读' }}
        </button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
  const props = defineProps({
    visible: { type: Boolean, default: false },
  })

  // 只向外暴露一个关闭事件
  const emit = defineEmits(['close'])

  // 内部维护倒计时状态
  const countdown = ref(5)
  let timer: any = null

  watch(
    () => [props.visible],
    ([isVisible]) => {
      if (isVisible === true) {
        countdown.value = 5
        timer = setInterval(() => {
          if (countdown.value > 0) {
            countdown.value--
          } else {
            clearInterval(timer)
          }
        }, 1000)
      } else {
        if (timer) clearInterval(timer)
      }
    }
  )

  const closeModal = () => {
    emit('close')
  }
</script>

<style scoped>
  .agreement-modal-overlay {
    position: fixed;
    inset: 0;
    background: rgba(0, 0, 0, 0.5);
    z-index: 2005;
    display: flex;
    align-items: center;
    justify-content: center;
    backdrop-filter: blur(4px);
  }

  .agreement-modal-content {
    background: #ffffff;
    width: 90%;
    max-width: 650px;
    max-height: 85vh;
    border-radius: 12px;
    display: flex;
    flex-direction: column;
    box-shadow: 0 20px 40px rgba(0, 0, 0, 0.2);
    animation: modalFadeIn 0.2s ease-out forwards;
  }

  @keyframes modalFadeIn {
    from {
      opacity: 0;
      transform: translateY(10px);
    }
    to {
      opacity: 1;
      transform: translateY(0);
    }
  }

  .agreement-header {
    padding: 1.8rem;
    border-bottom: 1px solid #e2e8f0;
    display: flex;
    justify-content: space-between;
    align-items: center;
    position: relative;
  }

  .agreement-header h3 {
    margin: 0;
    font-size: 1.2rem;
    color: #1e293b;
    font-weight: 700;
    position: absolute;
    left: 50%;
    transform: translateX(-50%);
  }
  .agreement-body {
    padding: 1.5rem 2rem;
    overflow-y: auto;
    color: #475569;
    line-height: 1.6;
    font-size: 0.95rem;
  }

  .agreement-body h4 {
    margin: 1.2rem 0 0.5rem 0;
    color: #1e293b;
    font-size: 1.05rem;
  }

  .agreement-body ul {
    padding-left: 1.5rem;
    margin: 0.5rem 0 1.2rem 0;
  }

  .agreement-body li {
    margin-bottom: 0.4rem;
  }

  .agreement-footer {
    padding: 1rem 1.5rem;
    border-top: 1px solid #e2e8f0;
    display: flex;
    justify-content: flex-end;
    background: #f8fafc;
    border-radius: 0 0 12px 12px;
  }
  .btn-submit {
    width: 180px;
    padding: 0.75rem;
    background: #9fc131;
    color: #000;
    border: none;
    border-radius: 30px;
    font-weight: 800;
    font-size: 1.2rem;
    letter-spacing: 4px;
    cursor: pointer;
  }

  .btn-submit.btn-disabled {
    background: #e2e8f0;
    color: #94a3b8;
    cursor: not-allowed;
    box-shadow: none;
    letter-spacing: normal;
  }
</style>
